#!/usr/bin/env python3
"""
Multi-Agent Orchestrator for Legal Document Processing
Coordinates the complete workflow from validation to final data consolidation
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum

from pydantic import BaseModel, Field

from agents.validation_agent import ValidationAgent, ValidationState
from agents.question_filter_agent import QuestionFilterAgent, QuestionFilterState
from agents.user_interaction_agent import UserInteractionAgent, UserInteractionState
from agents.secondary_validation_agent import SecondaryValidationAgent, SecondaryValidationState
from agents.data_consolidation_agent import DataConsolidationAgent, DataConsolidationState


class WorkflowStatus(Enum):
    """Status of the multi-agent workflow"""
    INITIALIZED = "initialized"
    VALIDATION_COMPLETED = "validation_completed"
    QUESTIONS_FILTERED = "questions_filtered"
    USER_RESPONSE_PROCESSED = "user_response_processed"
    DOCUMENT_UPLOADED = "document_uploaded"
    SECONDARY_VALIDATION_COMPLETED = "secondary_validation_completed"
    DATA_CONSOLIDATED = "data_consolidated"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowState(BaseModel):
    """State for the complete multi-agent workflow"""
    document_id: str
    extracted_metadata: Dict[str, Any]
    workflow_status: WorkflowStatus = WorkflowStatus.INITIALIZED
    validation_state: Optional[ValidationState] = None
    question_filter_state: Optional[QuestionFilterState] = None
    user_interaction_state: Optional[UserInteractionState] = None
    secondary_validation_state: Optional[SecondaryValidationState] = None
    data_consolidation_state: Optional[DataConsolidationState] = None
    workflow_timestamp: str
    error_message: Optional[str] = None


class MultiAgentOrchestrator:
    """
    Multi-Agent Orchestrator for Legal Document Processing
    
    Complete workflow:
    1. ValidationAgent - Extract and validate fields from original document
    2. QuestionFilterAgent - Filter missing fields against question set
    3. UserInteractionAgent - Handle user response and document upload
    4. SecondaryValidationAgent - Extract and validate from uploaded document
    5. DataConsolidationAgent - Merge data and create final_input.json
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.MultiAgentOrchestrator")
        
        # Initialize all agents
        self.validation_agent = ValidationAgent()
        self.question_filter_agent = QuestionFilterAgent()
        self.user_interaction_agent = UserInteractionAgent()
        self.secondary_validation_agent = SecondaryValidationAgent()
        self.data_consolidation_agent = DataConsolidationAgent()

    async def run_complete_workflow(self, document_id: str, extracted_metadata: Dict[str, Any],
                                  user_response: str = "no", uploaded_file: Optional[Dict[str, Any]] = None) -> WorkflowState:
        """
        Run the complete multi-agent workflow
        
        Args:
            document_id: Unique document identifier
            extracted_metadata: Metadata extracted from original document
            user_response: User response to questions ("yes" or "no")
            uploaded_file: Optional uploaded file data for secondary validation
            
        Returns:
            WorkflowState with complete workflow results
        """
        self.logger.info(f"Starting complete workflow for document {document_id}")
        
        # Initialize workflow state
        state = WorkflowState(
            document_id=document_id,
            extracted_metadata=extracted_metadata,
            workflow_timestamp=datetime.now().isoformat()
        )
        
        try:
            # Step 1: Initial Validation
            self.logger.info("Step 1: Running initial validation")
            state.validation_state = await self.validation_agent.validate_document(extracted_metadata, document_id)
            state.workflow_status = WorkflowStatus.VALIDATION_COMPLETED
            
            # Step 2: Question Filtering
            self.logger.info("Step 2: Filtering questions")
            state.question_filter_state = await self.question_filter_agent.filter_questions(state.validation_state)
            state.workflow_status = WorkflowStatus.QUESTIONS_FILTERED
            
            # Step 3: User Interaction
            self.logger.info("Step 3: Processing user interaction")
            state.user_interaction_state = await self.user_interaction_agent.process_user_response(
                state.question_filter_state, user_response
            )
            state.workflow_status = WorkflowStatus.USER_RESPONSE_PROCESSED
            
            # Step 4: Document Upload (if user said yes)
            if user_response.lower() == "yes" and uploaded_file:
                self.logger.info("Step 4: Processing document upload")
                state.user_interaction_state = await self.user_interaction_agent.process_document_upload(
                    state.user_interaction_state, uploaded_file
                )
                state.workflow_status = WorkflowStatus.DOCUMENT_UPLOADED
                
                # Step 5: Secondary Validation
                if self.user_interaction_agent.should_proceed_to_secondary_validation(state.user_interaction_state):
                    self.logger.info("Step 5: Running secondary validation")
                    state.secondary_validation_state = await self.secondary_validation_agent.validate_uploaded_document(
                        state.user_interaction_state, state.validation_state
                    )
                    state.workflow_status = WorkflowStatus.SECONDARY_VALIDATION_COMPLETED
                    
                    # Step 6: Data Consolidation
                    self.logger.info("Step 6: Consolidating data")
                    state.data_consolidation_state = await self.data_consolidation_agent.consolidate_data(
                        state.validation_state, state.secondary_validation_state
                    )
                    state.workflow_status = WorkflowStatus.DATA_CONSOLIDATED
                else:
                    self.logger.info("Skipping secondary validation - user did not upload document")
            else:
                self.logger.info("Skipping document upload - user said no or no file provided")
            
            # Mark workflow as completed
            state.workflow_status = WorkflowStatus.COMPLETED
            self.logger.info(f"Complete workflow finished for document {document_id}")
            
            return state
            
        except Exception as e:
            self.logger.error(f"Workflow failed: {str(e)}")
            state.workflow_status = WorkflowStatus.FAILED
            state.error_message = str(e)
            raise

    def get_workflow_summary(self, state: WorkflowState) -> Dict[str, Any]:
        """Get comprehensive summary of workflow results"""
        
        summary = {
            "document_id": state.document_id,
            "workflow_status": state.workflow_status.value,
            "workflow_timestamp": state.workflow_timestamp,
            "error_message": state.error_message
        }
        
        # Add validation summary
        if state.validation_state:
            summary["initial_validation"] = {
                "total_fields": len(state.validation_state.expected_fields),
                "found_fields": len(state.validation_state.found_fields),
                "missing_fields": len(state.validation_state.missing_fields),
                "completion_rate": len(state.validation_state.found_fields) / len(state.validation_state.expected_fields) if state.validation_state.expected_fields else 0
            }
        
        # Add question filtering summary
        if state.question_filter_state:
            summary["question_filtering"] = {
                "total_missing_fields": len(state.question_filter_state.original_validation_state.missing_fields),
                "relevant_missing_fields": len(state.question_filter_state.filtered_questions),
                "questions_generated": len(state.question_filter_state.filtered_questions)
            }
        
        # Add user interaction summary
        if state.user_interaction_state:
            summary["user_interaction"] = {
                "user_response": state.user_interaction_state.user_response,
                "processing_status": state.user_interaction_state.processing_status,
                "should_proceed_to_secondary": self.user_interaction_agent.should_proceed_to_secondary_validation(state.user_interaction_state)
            }
            
            if state.user_interaction_state.uploaded_document:
                summary["user_interaction"]["uploaded_file"] = {
                    "filename": state.user_interaction_state.uploaded_document.filename,
                    "file_size": state.user_interaction_state.uploaded_document.file_size,
                    "status": state.user_interaction_state.uploaded_document.status.value
                }
        
        # Add secondary validation summary
        if state.secondary_validation_state:
            summary["secondary_validation"] = self.secondary_validation_agent.get_secondary_validation_summary(state.secondary_validation_state)
        
        # Add data consolidation summary
        if state.data_consolidation_state:
            summary["data_consolidation"] = self.data_consolidation_agent.get_consolidation_summary(state.data_consolidation_state)
        
        return summary

    def generate_workflow_report(self, state: WorkflowState) -> str:
        """Generate comprehensive workflow report"""
        
        report = f"""
# Multi-Agent Workflow Report

## 📊 Workflow Summary
- **Document ID**: {state.document_id}
- **Status**: {state.workflow_status.value}
- **Timestamp**: {state.workflow_timestamp}
"""
        
        if state.error_message:
            report += f"- **Error**: {state.error_message}\n"
        
        # Initial Validation
        if state.validation_state:
            report += f"""
## 🔍 Initial Validation
- **Total Fields**: {len(state.validation_state.expected_fields)}
- **Found Fields**: {len(state.validation_state.found_fields)}
- **Missing Fields**: {len(state.validation_state.missing_fields)}
- **Completion Rate**: {len(state.validation_state.found_fields) / len(state.validation_state.expected_fields) * 100:.1f}%
"""
        
        # Question Filtering
        if state.question_filter_state:
            report += f"""
## ❓ Question Filtering
- **Total Missing Fields**: {len(state.question_filter_state.original_validation_state.missing_fields)}
- **Relevant Missing Fields**: {len(state.question_filter_state.filtered_questions)}
- **Questions Generated**: {len(state.question_filter_state.filtered_questions)}
"""
        
        # User Interaction
        if state.user_interaction_state:
            report += f"""
## 👤 User Interaction
- **User Response**: {state.user_interaction_state.user_response}
- **Processing Status**: {state.user_interaction_state.processing_status}
"""
            
            if state.user_interaction_state.uploaded_document:
                report += f"""
### 📁 Uploaded Document
- **Filename**: {state.user_interaction_state.uploaded_document.filename}
- **File Size**: {state.user_interaction_state.uploaded_document.file_size} bytes
- **Status**: {state.user_interaction_state.uploaded_document.status.value}
"""
        
        # Secondary Validation
        if state.secondary_validation_state:
            secondary_summary = self.secondary_validation_agent.get_secondary_validation_summary(state.secondary_validation_state)
            report += f"""
## 🔍 Secondary Validation
- **Target Fields**: {secondary_summary['total_target_fields']}
- **Found Fields**: {secondary_summary['found_fields_count']}
- **Success Rate**: {secondary_summary['success_rate']:.1%}
"""
        
        # Data Consolidation
        if state.data_consolidation_state:
            consolidation_summary = self.data_consolidation_agent.get_consolidation_summary(state.data_consolidation_state)
            report += f"""
## 🔗 Data Consolidation
- **Final Completion Rate**: {consolidation_summary['completion_rate']:.1%}
- **Total Found Fields**: {consolidation_summary['found_fields_count']}/{consolidation_summary['total_fields']}
- **Original Source**: {consolidation_summary['original_found_count']} fields
- **Secondary Source**: {consolidation_summary['secondary_found_count']} fields
- **Final Input Path**: {consolidation_summary['final_input_path']}
"""
        
        report += f"""
## 🎯 Final Results
- **Workflow Status**: {state.workflow_status.value}
- **Document ID**: {state.document_id}
- **Generated**: {state.workflow_timestamp}

---
*Generated on: {datetime.now().isoformat()}*
"""
        
        return report

    def get_final_input_data(self, state: WorkflowState) -> Optional[Dict[str, Any]]:
        """Get final input data if consolidation was completed"""
        
        if state.data_consolidation_state and state.data_consolidation_state.consolidated_data:
            return self.data_consolidation_agent.get_final_input_data(state.data_consolidation_state)
        
        return None

    def cleanup_workflow(self, state: WorkflowState) -> bool:
        """Clean up temporary files and resources"""
        
        try:
            # Clean up uploaded files
            if state.user_interaction_state and state.user_interaction_state.uploaded_document:
                self.user_interaction_agent.cleanup_uploaded_files(state.user_interaction_state)
            
            self.logger.info("Workflow cleanup completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Workflow cleanup failed: {str(e)}")
            return False


# Example usage and testing
async def test_multi_agent_orchestrator():
    """Test the complete multi-agent workflow"""
    
    # Sample extracted metadata
    sample_metadata = {
        "text": "Sample LOI text with some information...",
        "structured_fields": {
            "Enterprise Value / Price": {"value": "$10,000,000", "confidence": 0.95},
            "Transaction Type": {"value": "Share Purchase", "confidence": 0.90}
        },
        "legal_entities": {
            "extracted_data": {
                "organizations": ["ABC Corp", "XYZ Inc"],
                "financial_terms": ["$10,000,000", "Share Purchase"]
            }
        }
    }
    
    # Test workflow with user saying "no"
    orchestrator = MultiAgentOrchestrator()
    
    print("Testing workflow with user response 'no'...")
    state = await orchestrator.run_complete_workflow(
        document_id="test_doc_001",
        extracted_metadata=sample_metadata,
        user_response="no"
    )
    
    summary = orchestrator.get_workflow_summary(state)
    print(f"Workflow completed with status: {summary['workflow_status']}")
    
    # Test workflow with user saying "yes" and uploading document
    print("\nTesting workflow with user response 'yes' and document upload...")
    
    # Mock uploaded file
    mock_uploaded_file = {
        "filename": "additional_info.pdf",
        "file_path": "/path/to/mock/file.pdf",
        "file_size": 1024,
        "content_type": "application/pdf"
    }
    
    # Note: This would fail in real testing since we don't have actual file
    # but it demonstrates the workflow structure
    try:
        state_with_upload = await orchestrator.run_complete_workflow(
            document_id="test_doc_002",
            extracted_metadata=sample_metadata,
            user_response="yes",
            uploaded_file=mock_uploaded_file
        )
        
        summary_with_upload = orchestrator.get_workflow_summary(state_with_upload)
        print(f"Workflow with upload completed with status: {summary_with_upload['workflow_status']}")
        
    except Exception as e:
        print(f"Expected error in test (no real file): {str(e)}")
    
    return state


if __name__ == "__main__":
    asyncio.run(test_multi_agent_orchestrator()) 