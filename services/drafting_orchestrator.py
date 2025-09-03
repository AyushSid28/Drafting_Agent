import asyncio
import json
import uuid
from typing import Dict, Any, AsyncGenerator, Optional
from datetime import datetime
import logging

from services.openai_service import OpenAIService
from services.document_processor import DocumentProcessor
from models import AgentType, AgentActivity, AgentStatus, LegalReference, AuditEntry

logger = logging.getLogger(__name__)

class DraftingOrchestrator:
    """Orchestrates the legal document drafting process"""
    
    def __init__(self, openai_service: OpenAIService, document_processor: DocumentProcessor):
        self.openai_service = openai_service
        self.document_processor = document_processor
        self.uploaded_documents = {}  # Store uploaded documents by file_id
        
    async def start_drafting(self, session_id: str, session_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """Start the complete drafting process"""
        
        try:
            logger.info(f"Starting drafting orchestration for session: {session_id}")
            
            # Update session status
            session_data["status"] = "processing"
            
            # Get uploaded document if available
            uploaded_document_text = None
            if session_data.get("file_id"):
                uploaded_document_text = await self._get_uploaded_document_text(session_data["file_id"])
                
                # Send document analysis update
                yield {
                    "type": "document_analysis",
                    "data": {
                        "message": "Analyzing uploaded document...",
                        "file_id": session_data["file_id"],
                        "status": "analyzing"
                    }
                }
                
                # Add audit entry
                session_data["audit_trail"].append({
                    "id": str(uuid.uuid4()),
                    "timestamp": datetime.now().isoformat(),
                    "action": "document_analysis",
                    "agent": "System",
                    "details": f"Analyzing uploaded document for context"
                })
                
                await asyncio.sleep(1)  # Small delay to show analysis
                
                yield {
                    "type": "document_analysis",
                    "data": {
                        "message": "Document analysis complete",
                        "file_id": session_data["file_id"],
                        "status": "complete"
                    }
                }
            
            # Send session update
            yield {
                "type": "session_update",
                "data": {
                    "session_id": session_id,
                    "status": "drafting",
                    "message": "Starting legal document drafting process"
                }
            }
            
            # Add audit entry for drafting start
            session_data["audit_trail"].append({
                "id": str(uuid.uuid4()),
                "timestamp": datetime.now().isoformat(),
                "action": "drafting_started",
                "agent": "System",
                "details": f"Started drafting process for {session_data.get('document_type', 'document')}"
            })
            
            # Stream the OpenAI drafting process
            current_agents = {}
            document_content = ""
            
            async for event in self.openai_service.start_legal_drafting(session_data, uploaded_document_text):
                
                if event["type"] == "agent_status":
                    # Initialize agents in session
                    session_data["agents"] = event["data"]["agents"]
                    yield event
                    
                elif event["type"] == "agent_activity":
                    # Update agent activity
                    agent_data = event["data"]
                    agent_id = agent_data["agent_id"]
                    
                    # Update current agents
                    current_agents[agent_id] = agent_data
                    
                    # Update session agents
                    session_data["agents"] = [
                        agent_data if agent.get("agent_id") == agent_id else agent
                        for agent in session_data.get("agents", [])
                    ]
                    
                    # Add to audit trail
                    session_data["audit_trail"].append({
                        "id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "action": "agent_activity",
                        "agent": agent_data["agent"],
                        "details": agent_data["activity"]
                    })
                    
                    yield event
                    
                elif event["type"] == "legal_references":
                    # Add legal references
                    references = event["data"]["references"]
                    session_data["legal_references"].extend(references)
                    
                    # Add to audit trail
                    session_data["audit_trail"].append({
                        "id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "action": "legal_references_added",
                        "agent": "Research Agent",
                        "details": f"Added {len(references)} legal references"
                    })
                    
                    yield event
                    
                elif event["type"] == "agents_completed":
                    # Update all agents to completed
                    session_data["agents"] = event["data"]["agents"]
                    
                    # Add to audit trail
                    session_data["audit_trail"].append({
                        "id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "action": "agents_completed",
                        "agent": "System",
                        "details": "All agents completed their tasks"
                    })
                    
                    yield event
                    
                elif event["type"] == "document_complete":
                    # Final document is ready
                    document_content = event["data"]["document"]
                    session_data["current_document"] = document_content
                    session_data["status"] = "completed"
                    
                    # Add to audit trail
                    session_data["audit_trail"].append({
                        "id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "action": "document_completed",
                        "agent": "System",
                        "details": f"Document drafting completed ({len(document_content)} characters)"
                    })
                    
                    yield event
                    
                elif event["type"] == "error":
                    # Handle error
                    session_data["status"] = "error"
                    
                    # Add to audit trail
                    session_data["audit_trail"].append({
                        "id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "action": "error",
                        "agent": "System",
                        "details": f"Error occurred: {event['data'].get('error', 'Unknown error')}"
                    })
                    
                    yield event
                    
                else:
                    # Pass through other events
                    yield event
                    
            # Final session update
            yield {
                "type": "session_complete",
                "data": {
                    "session_id": session_id,
                    "status": session_data["status"],
                    "message": "Legal document drafting process completed",
                    "document_length": len(document_content),
                    "agents_count": len(session_data.get("agents", [])),
                    "references_count": len(session_data.get("legal_references", [])),
                    "audit_entries": len(session_data.get("audit_trail", []))
                }
            }
            
        except Exception as e:
            logger.error(f"Error in drafting orchestration: {str(e)}")
            
            # Update session status
            session_data["status"] = "error"
            
            # Add error to audit trail
            session_data["audit_trail"].append({
                "id": str(uuid.uuid4()),
                "timestamp": datetime.now().isoformat(),
                "action": "orchestration_error",
                "agent": "System",
                "details": f"Orchestration error: {str(e)}"
            })
            
            yield {
                "type": "error",
                "data": {
                    "error": str(e),
                    "message": "An error occurred during the drafting process"
                }
            }
            
    async def add_clause(self, session_id: str, clause: str) -> str:
        """Add a clause to an existing document"""
        
        try:
            # This would be implemented to get the current document from session
            # For now, we'll simulate getting it from a session store
            current_document = ""  # This should come from active_sessions[session_id]
            
            # Use OpenAI service to add the clause
            updated_document = await self.openai_service.add_clause_to_document(current_document, clause)
            
            return updated_document
            
        except Exception as e:
            logger.error(f"Error adding clause: {str(e)}")
            raise
            
    async def _get_uploaded_document_text(self, file_id: str) -> Optional[str]:
        """Get text content from uploaded document"""
        
        try:
            if file_id in self.uploaded_documents:
                return self.uploaded_documents[file_id]["text"]
            
            # If not in memory, try to load from file system
            upload_dir = "uploads"
            file_path = None
            
            # Look for file with matching ID
            import os
            if os.path.exists(upload_dir):
                for filename in os.listdir(upload_dir):
                    if filename.startswith(file_id):
                        file_path = os.path.join(upload_dir, filename)
                        break
                        
            if file_path and os.path.exists(file_path):
                text = await self.document_processor.extract_text(file_path)
                
                # Cache it
                self.uploaded_documents[file_id] = {
                    "text": text,
                    "file_path": file_path
                }
                
                return text
                
            return None
            
        except Exception as e:
            logger.error(f"Error getting uploaded document text: {str(e)}")
            return None
            
    async def store_uploaded_document(self, file_id: str, file_path: str, extracted_text: str):
        """Store uploaded document data"""
        
        self.uploaded_documents[file_id] = {
            "text": extracted_text,
            "file_path": file_path,
            "timestamp": datetime.now().isoformat()
        }
        
    def get_session_summary(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get a summary of the current session"""
        
        return {
            "session_id": session_data.get("session_id"),
            "status": session_data.get("status"),
            "document_type": session_data.get("document_type"),
            "party_a": session_data.get("party_a"),
            "party_b": session_data.get("party_b"),
            "jurisdiction": session_data.get("jurisdiction"),
            "effective_date": session_data.get("effective_date"),
            "has_uploaded_document": bool(session_data.get("file_id")),
            "document_length": len(session_data.get("current_document", "")),
            "agents_count": len(session_data.get("agents", [])),
            "references_count": len(session_data.get("legal_references", [])),
            "audit_entries": len(session_data.get("audit_trail", [])),
            "created_at": session_data.get("created_at"),
            "completed_agents": len([
                agent for agent in session_data.get("agents", [])
                if agent.get("status") == AgentStatus.COMPLETED.value
            ])
        }
        
    async def cleanup_session(self, session_id: str, session_data: Dict[str, Any]):
        """Clean up session resources"""
        
        try:
            # Clean up uploaded documents
            if session_data.get("file_id"):
                file_id = session_data["file_id"]
                if file_id in self.uploaded_documents:
                    file_path = self.uploaded_documents[file_id].get("file_path")
                    if file_path:
                        self.document_processor.cleanup_file(file_path)
                    del self.uploaded_documents[file_id]
                    
            logger.info(f"Cleaned up session: {session_id}")
            
        except Exception as e:
            logger.error(f"Error cleaning up session {session_id}: {str(e)}")
            
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        return len(self.uploaded_documents) 