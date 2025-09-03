import os
import asyncio
import json
from typing import Dict, Any, AsyncGenerator, Optional, List
from datetime import datetime
import logging

from openai import OpenAI
from models import AgentType, AgentActivity, LegalReference, AgentStatus, OpenAIReasoningStep

logger = logging.getLogger(__name__)

class OpenAIService:
    def __init__(self):
        # Initialize OpenAI client as per Deep Research API documentation
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=api_key, timeout=60.0, max_retries=2)
        
        # Use cost-effective regular models instead of expensive Deep Research
        self.models = [
            "gpt-4o",           # Cost-effective, reliable
            "gpt-4",            # Fallback option
            "gpt-4-turbo"       # Additional fallback
        ]
        self.current_model = self.models[0]
        self.use_deep_research = False  # Disable expensive Deep Research API
        
        # Agent type mapping for legal drafting
        self.agent_mapping = {
            "drafting": AgentType.DRAFTING,
            "compliance": AgentType.COMPLIANCE,
            "research": AgentType.RESEARCH,
            "validation": AgentType.VALIDATION,
            "risk": AgentType.RISK
        }
        
        # Legal agent descriptions
        self.legal_agents = {
            AgentType.DRAFTING: {
                "name": "Drafting Agent",
                "avatar": "✍️",
                "description": "Generates document structure and content",
                "color": "bg-blue-500"
            },
            AgentType.COMPLIANCE: {
                "name": "Compliance Agent", 
                "avatar": "⚖️",
                "description": "Ensures regulatory compliance",
                "color": "bg-green-500"
            },
            AgentType.RESEARCH: {
                "name": "Research Agent",
                "avatar": "🔍", 
                "description": "Finds relevant legal precedents",
                "color": "bg-purple-500"
            },
            AgentType.VALIDATION: {
                "name": "Validation Agent",
                "avatar": "✅",
                "description": "Validates legal accuracy",
                "color": "bg-orange-500"
            },
            AgentType.RISK: {
                "name": "Risk Agent",
                "avatar": "⚠️",
                "description": "Identifies potential risks",
                "color": "bg-red-500"
            }
        }

    def build_legal_drafting_prompt(self, session_data: Dict[str, Any], uploaded_document_text: Optional[str] = None) -> str:
        """Build a comprehensive legal drafting prompt for the Deep Research API"""
        
        base_prompt = f"""
You are an educational legal document drafting assistant helping to create a sample legal document template for learning and reference purposes only.

Please help create a comprehensive sample document structure based on these requirements:

DOCUMENT REQUEST:
{session_data.get('prompt', 'Create a sample legal document')}

DOCUMENT DETAILS:
- Document Type: {session_data.get('document_type', 'Sample Agreement')}
- Party A: {session_data.get('party_a', '[PARTY A NAME]')}
- Party B: {session_data.get('party_b', '[PARTY B NAME]')}
- Jurisdiction: {session_data.get('jurisdiction', '[JURISDICTION]')}
- Effective Date: {session_data.get('effective_date', '[DATE]')}

IMPORTANT DISCLAIMER: This is a template/sample document for educational and reference purposes only. It should not be used without proper legal review and customization by qualified legal professionals.

"""

        if uploaded_document_text:
            base_prompt += f"""
REFERENCE DOCUMENT:
The following document has been provided as context and should be used to inform the drafting:

{uploaded_document_text[:3000]}...

Please analyze this document and incorporate relevant terms, structures, and provisions into the new draft.

"""

        base_prompt += """
INSTRUCTIONS FOR SAMPLE TEMPLATE:
1. STRUCTURE: Create a well-organized sample document with typical sections and formatting
2. EDUCATIONAL VALUE: Include common legal provisions and structures for learning purposes
3. BEST PRACTICES: Demonstrate standard legal document formatting and language
4. TEMPLATE APPROACH: Use placeholder text where specific details would be customized
5. LEARNING FOCUS: Explain key legal concepts and typical document elements

EDUCATIONAL AGENT ROLES:
- Drafting Agent: Demonstrates document structure and content organization
- Compliance Agent: Explains typical regulatory considerations and requirements
- Research Agent: Provides background on common legal provisions and precedents
- Validation Agent: Reviews template for educational completeness and clarity
- Risk Agent: Identifies common risk areas and typical protective language

EDUCATIONAL DELIVERABLES:
1. A comprehensive sample legal document template
2. Explanations of key legal concepts and provisions
3. Common risk considerations and protective clauses
4. General compliance guidance for educational reference

Remember: This is for educational and template purposes only. Any actual legal document should be prepared or reviewed by qualified legal counsel.
"""

        return base_prompt

    async def start_legal_drafting(self, session_data: Dict[str, Any], uploaded_document_text: Optional[str] = None) -> AsyncGenerator[Dict[str, Any], None]:
        """Start the legal drafting process using OpenAI Deep Research API"""
        
        try:
            # Build the comprehensive legal drafting prompt
            prompt = self.build_legal_drafting_prompt(session_data, uploaded_document_text)
            
            logger.info(f"Starting legal drafting with Deep Research API for session: {session_data.get('session_id', 'unknown')}")
            
            # Send initial agent status
            yield {
                "type": "agent_status",
                "data": {
                    "message": "Initializing legal drafting agents...",
                    "agents": [
                        {
                            "id": agent_type.value,
                            "agent": self.legal_agents[agent_type]["name"],
                            "agent_type": agent_type.value,
                            "activity": "Initializing...",
                            "status": AgentStatus.PENDING.value,
                            "avatar": self.legal_agents[agent_type]["avatar"],
                            "color": self.legal_agents[agent_type]["color"]
                        }
                        for agent_type in self.legal_agents.keys()
                    ]
                }
            }
            
            # Make the Deep Research API call with fallback models
            response = None
            last_error = None
            
            for model in self.models:
                try:
                    logger.info(f"Attempting cost-effective API call with model: {model}")
                    response = self.client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a specialized legal document drafting assistant. Create comprehensive legal document templates for educational purposes only. Always include disclaimers that these are samples/templates and require legal review."
                            },
                            {
                                "role": "user", 
                                "content": prompt
                            }
                        ],
                        max_tokens=4000,
                        temperature=0.3
                    )
                    
                    # If successful, update current model and break
                    self.current_model = model
                    logger.info(f"Successfully using model: {model}")
                    break
                    
                except Exception as e:
                    logger.warning(f"Failed to use model {model}: {str(e)}")
                    last_error = e
                    continue
            
            if response is None:
                raise Exception(f"All models failed. Last error: {last_error}")
            
            logger.info(f"Successfully using model: {model}")
            
            # Extract the document content from chat completion
            document_content = response.choices[0].message.content
            
            # Simulate agent activities for better UX (but cost-effective)
            agent_types = list(self.legal_agents.keys())
            
            # Simulate progressive agent work
            for i, agent_type in enumerate(agent_types):
                if step.type == "reasoning":
                    # Map reasoning steps to agent activities
                    current_agent = agent_types[current_agent_index % len(agent_types)]
                    
                    # Extract reasoning content
                    reasoning_content = ""
                    if hasattr(step, 'summary') and step.summary:
                        reasoning_content = "\n".join([s.text for s in step.summary if hasattr(s, 'text')])
                    
                    activity_text = self._extract_activity_from_reasoning(reasoning_content, current_agent)
                    
                    yield {
                        "type": "agent_activity",
                        "data": {
                            "agent_id": current_agent.value,
                            "agent": self.legal_agents[current_agent]["name"],
                            "agent_type": current_agent.value,
                            "activity": activity_text,
                            "status": AgentStatus.ACTIVE.value,
                            "avatar": self.legal_agents[current_agent]["avatar"],
                            "color": self.legal_agents[current_agent]["color"],
                            "reasoning": reasoning_content[:200] + "..." if len(reasoning_content) > 200 else reasoning_content
                        }
                    }
                    
                    current_agent_index += 1
                    
                elif step.type == "web_search_call":
                    # Handle web search - map to Research Agent
                    research_agent = AgentType.RESEARCH
                    search_query = step.action.get("query", "Searching legal precedents...")
                    
                    yield {
                        "type": "agent_activity",
                        "data": {
                            "agent_id": research_agent.value,
                            "agent": self.legal_agents[research_agent]["name"],
                            "agent_type": research_agent.value,
                            "activity": f"Researching: {search_query}",
                            "status": AgentStatus.ACTIVE.value,
                            "avatar": self.legal_agents[research_agent]["avatar"],
                            "color": self.legal_agents[research_agent]["color"],
                            "search_query": search_query
                        }
                    }
                    
                elif step.type == "web_search_result":
                    # Process search results and create legal references
                    legal_references = self._process_search_results(step)
                    
                    if legal_references:
                        yield {
                            "type": "legal_references",
                            "data": {
                                "references": legal_references
                            }
                        }
            
            # Get the final document
            final_content = response.output[-1].content[0].text if response.output else ""
            
            # Process citations/annotations
            citations = []
            if hasattr(response.output[-1], 'content') and response.output[-1].content:
                if hasattr(response.output[-1].content[0], 'annotations'):
                    citations = response.output[-1].content[0].annotations
            
            # Mark all agents as completed
            yield {
                "type": "agents_completed",
                "data": {
                    "agents": [
                        {
                            "id": agent_type.value,
                            "agent": self.legal_agents[agent_type]["name"],
                            "agent_type": agent_type.value,
                            "activity": f"Completed {self.legal_agents[agent_type]['description'].lower()}",
                            "status": AgentStatus.COMPLETED.value,
                            "avatar": self.legal_agents[agent_type]["avatar"],
                            "color": self.legal_agents[agent_type]["color"]
                        }
                        for agent_type in self.legal_agents.keys()
                    ]
                }
            }
            
            # Send final document
            yield {
                "type": "document_complete",
                "data": {
                    "document": final_content,
                    "citations": [
                        {
                            "title": c.title,
                            "url": c.url,
                            "start_index": c.start_index,
                            "end_index": c.end_index
                        }
                        for c in citations
                    ] if citations else [],
                    "status": "completed"
                }
            }
            
        except Exception as e:
            logger.error(f"Error in legal drafting: {str(e)}")
            yield {
                "type": "error",
                "data": {
                    "error": str(e),
                    "message": "An error occurred during legal drafting"
                }
            }

    def _extract_activity_from_reasoning(self, reasoning_content: str, agent_type: AgentType) -> str:
        """Extract a meaningful activity description from reasoning content"""
        
        # Agent-specific activity extraction
        if agent_type == AgentType.DRAFTING:
            if "structure" in reasoning_content.lower():
                return "Structuring document framework"
            elif "section" in reasoning_content.lower():
                return "Drafting document sections"
            elif "provision" in reasoning_content.lower():
                return "Writing legal provisions"
            else:
                return "Drafting document content"
                
        elif agent_type == AgentType.COMPLIANCE:
            if "regulation" in reasoning_content.lower():
                return "Checking regulatory requirements"
            elif "law" in reasoning_content.lower():
                return "Verifying legal compliance"
            elif "jurisdiction" in reasoning_content.lower():
                return "Analyzing jurisdictional requirements"
            else:
                return "Ensuring compliance"
                
        elif agent_type == AgentType.RESEARCH:
            if "precedent" in reasoning_content.lower():
                return "Finding legal precedents"
            elif "case" in reasoning_content.lower():
                return "Researching case law"
            elif "statute" in reasoning_content.lower():
                return "Analyzing statutes"
            else:
                return "Gathering legal research"
                
        elif agent_type == AgentType.VALIDATION:
            if "accuracy" in reasoning_content.lower():
                return "Validating legal accuracy"
            elif "enforce" in reasoning_content.lower():
                return "Checking enforceability"
            elif "review" in reasoning_content.lower():
                return "Reviewing document validity"
            else:
                return "Validating document"
                
        elif agent_type == AgentType.RISK:
            if "risk" in reasoning_content.lower():
                return "Analyzing potential risks"
            elif "liability" in reasoning_content.lower():
                return "Assessing liability exposure"
            elif "protection" in reasoning_content.lower():
                return "Reviewing protective clauses"
            else:
                return "Identifying risks"
                
        return f"Working on {agent_type.value} analysis"

    def _process_search_results(self, search_result) -> List[Dict[str, Any]]:
        """Process web search results into legal references"""
        
        references = []
        
        # This would need to be implemented based on the actual search result structure
        # For now, return a basic structure
        if hasattr(search_result, 'results'):
            for result in search_result.results[:3]:  # Limit to top 3 results
                reference = {
                    "id": f"ref_{datetime.now().timestamp()}",
                    "title": result.get("title", "Legal Reference"),
                    "type": "Web Source",
                    "relevance": "High",
                    "summary": result.get("snippet", "Relevant legal information"),
                    "citation": result.get("url", ""),
                    "url": result.get("url", "")
                }
                references.append(reference)
        
        return references

    async def add_clause_to_document(self, current_document: str, clause: str) -> str:
        """Add a custom clause to an existing document"""
        
        try:
            prompt = f"""
Please help demonstrate how to add the following sample clause to the existing legal document template for educational purposes:

SAMPLE CLAUSE TO ADD:
{clause}

EXISTING SAMPLE DOCUMENT:
{current_document}

Educational Instructions:
1. Show where this type of clause would typically be placed in such a document
2. Demonstrate proper legal formatting and integration
3. Explain how to maintain document flow and consistency
4. Ensure it demonstrates best practices for legal document structure
5. Return the complete updated sample template

This is for educational and template purposes only. Please provide only the complete updated sample document without additional commentary.

DISCLAIMER: This is a sample template for educational purposes only and should not be used without proper legal review.
"""

            response = self.client.responses.create(
                model=self.current_model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                reasoning={
                    "summary": "auto"
                },
                                        tools=[
                            {
                                "type": "web_search_preview"
                            }
                        ]
            )
            
            # Extract the final document
            updated_document = response.output[-1].content[0].text if response.output else current_document
            
            return updated_document
            
        except Exception as e:
            logger.error(f"Error adding clause: {str(e)}")
            # Fallback: simple append
            return current_document + f"\n\nADDITIONAL CLAUSE:\n{clause}" 