#!/usr/bin/env python3
"""
User Interaction Agent for Legal Document Processing
Handles user responses and document uploads for missing field completion
"""

import asyncio
import json
import logging
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field

from base_agent import BaseAgent
from agents.question_filter_agent import QuestionFilterState
from services.document_processor import DocumentProcessor


class UploadStatus(Enum):
    """Status of document upload"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class UploadedDocument(BaseModel):
    """Model for uploaded document"""
    file_id: str
    filename: str
    file_path: str
    file_size: int
    upload_timestamp: str
    status: UploadStatus
    validation_result: Optional[Dict[str, Any]] = None
    extracted_text: Optional[str] = None
    error_message: Optional[str] = None


class UserInteractionState(BaseModel):
    """State for user interaction process"""
    question_filter_state: QuestionFilterState
    user_response: str  # "yes" or "no"
    uploaded_document: Optional[UploadedDocument] = None
    upload_timestamp: str
    processing_status: str = "pending"


class UserInteractionAgent(BaseAgent):
    """
    User Interaction Agent for Legal Document Processing
    
    Responsibilities:
    1. Handle user response to question filtering
    2. Process document uploads for missing field completion
    3. Validate uploaded documents
    4. Prepare data for secondary validation
    5. Manage temporary file storage and cleanup
    """
    
    def __init__(self):
        super().__init__("user_interaction_agent")
        self.logger = logging.getLogger(f"{__name__}.UserInteractionAgent")
        
        # Initialize document processor
        self.document_processor = DocumentProcessor()
        
        # Create upload directory
        self.upload_dir = Path("uploads/temp")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Maximum file size (10MB)
        self.max_file_size = 10 * 1024 * 1024

    async def process_user_response(self, question_filter_state: QuestionFilterState, user_response: str) -> UserInteractionState:
        """
        Process user response to whether they want to answer questions
        
        Args:
            question_filter_state: State from question filter agent
            user_response: "yes" or "no"
            
        Returns:
            UserInteractionState with user response
        """
        self.logger.info(f"Processing user response: {user_response}")
        
        if user_response.lower() not in ["yes", "no"]:
            raise ValueError("User response must be 'yes' or 'no'")
        
        # Update question filter state with user response
        updated_question_state = self._update_question_state(question_filter_state, user_response)
        
        # Create user interaction state
        state = UserInteractionState(
            question_filter_state=updated_question_state,
            user_response=user_response.lower(),
            upload_timestamp=datetime.now().isoformat(),
            processing_status="pending"
        )
        
        self.logger.info(f"User response processed: {user_response}")
        return state

    async def process_document_upload(self, state: UserInteractionState, uploaded_file: Dict[str, Any]) -> UserInteractionState:
        """
        Process uploaded document for missing field completion
        
        Args:
            state: Current user interaction state
            uploaded_file: Dictionary with file information
                {
                    "filename": str,
                    "file_path": str,
                    "file_size": int,
                    "content_type": str
                }
            
        Returns:
            Updated state with uploaded document information
        """
        self.logger.info(f"Processing document upload: {uploaded_file.get('filename')}")
        self.logger.info(f"Uploaded file keys: {list(uploaded_file.keys())}")
        
        try:
            # Validate user wants to proceed
            if state.user_response != "yes":
                raise ValueError("User did not choose to answer questions")
            
            # Generate unique file ID
            file_id = str(uuid4())
            original_filename = uploaded_file.get("filename", "unknown")
            
            # Handle both file_path and content scenarios
            if "file_path" in uploaded_file:
                original_file_path = uploaded_file.get("file_path")
                self.logger.info(f"Using file_path: {original_file_path}")
                
                # Validate file exists
                if not original_file_path or not os.path.exists(original_file_path):
                    raise FileNotFoundError(f"Uploaded file not found: {original_file_path}")
                    
                # Use existing file
                file_size = os.path.getsize(original_file_path)
                source_file_path = original_file_path
                
            elif "content" in uploaded_file:
                # Create temporary file from content
                content = uploaded_file.get("content")
                file_size = len(content)
                self.logger.info(f"Using content, size: {file_size} bytes")
                
                # Create temporary file
                temp_dir = Path("uploads/temp")
                temp_dir.mkdir(parents=True, exist_ok=True)
                source_file_path = temp_dir / f"{file_id}_{original_filename}"
                
                # Write content to file
                with open(source_file_path, "wb") as f:
                    f.write(content)
                    
                self.logger.info(f"Created temporary file: {source_file_path}")
            else:
                raise ValueError("Uploaded file must have either 'file_path' or 'content'")
            
            # Check file size
            if file_size > self.max_file_size:
                raise ValueError(f"File size ({file_size} bytes) exceeds maximum allowed size ({self.max_file_size} bytes)")
            
            # Create safe filename
            safe_filename = self._create_safe_filename(original_filename)
            new_file_path = self.upload_dir / f"{file_id}_{safe_filename}"
            
            # Copy file to upload directory
            shutil.copy2(source_file_path, new_file_path)
            
            # Validate document using document processor
            validation_result = self.document_processor.validate_document(str(new_file_path))
            
            if not validation_result["is_valid"]:
                # Clean up invalid file
                self._cleanup_file(new_file_path)
                raise ValueError(f"Document validation failed: {', '.join(validation_result['errors'])}")
            
            # Extract text from document
            extracted_text = await self.document_processor.extract_text(str(new_file_path))
            
            # Create uploaded document object
            uploaded_doc = UploadedDocument(
                file_id=file_id,
                filename=original_filename,
                file_path=str(new_file_path),
                file_size=file_size,
                upload_timestamp=datetime.now().isoformat(),
                status=UploadStatus.COMPLETED,
                validation_result=validation_result,
                extracted_text=extracted_text
            )
            
            # Update state
            state.uploaded_document = uploaded_doc
            state.processing_status = "completed"
            
            self.logger.info(f"Document upload completed successfully: {file_id}")
            return state
            
        except Exception as e:
            self.logger.error(f"Document upload failed: {str(e)}")
            
            # Clean up file if it was created
            if 'new_file_path' in locals():
                self._cleanup_file(new_file_path)
            
            # Create failed document object
            failed_doc = UploadedDocument(
                file_id=file_id if 'file_id' in locals() else str(uuid4()),
                filename=uploaded_file.get("filename", "unknown"),
                file_path=uploaded_file.get("file_path", ""),
                file_size=uploaded_file.get("file_size", 0),
                upload_timestamp=datetime.now().isoformat(),
                status=UploadStatus.FAILED,
                error_message=str(e)
            )
            
            state.uploaded_document = failed_doc
            state.processing_status = "failed"
            
            raise

    def _update_question_state(self, question_state: QuestionFilterState, user_response: str) -> QuestionFilterState:
        """Update question filter state with user response"""
        question_state.user_response = user_response.lower()
        return question_state

    def _create_safe_filename(self, filename: str) -> str:
        """Create a safe filename for storage"""
        # Remove or replace unsafe characters
        safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
        safe_filename = "".join(c for c in filename if c in safe_chars)
        
        # Limit length
        if len(safe_filename) > 100:
            name, ext = os.path.splitext(safe_filename)
            safe_filename = name[:95] + ext
        
        return safe_filename or "uploaded_file"

    def _cleanup_file(self, file_path: Path) -> bool:
        """Clean up uploaded file"""
        try:
            if file_path.exists():
                file_path.unlink()
                self.logger.info(f"Cleaned up file: {file_path}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error cleaning up file {file_path}: {str(e)}")
            return False

    def should_proceed_to_secondary_validation(self, state: UserInteractionState) -> bool:
        """
        Determine if we should proceed to secondary validation
        
        Returns:
            True if user uploaded a valid document
        """
        return (state.user_response == "yes" and 
                state.uploaded_document is not None and
                state.uploaded_document.status == UploadStatus.COMPLETED)

    def get_uploaded_document_data(self, state: UserInteractionState) -> Dict[str, Any]:
        """
        Get uploaded document data for secondary validation
        
        Returns:
            Dictionary with document data for processing
        """
        if not state.uploaded_document:
            raise ValueError("No uploaded document available")
        
        return {
            "file_id": state.uploaded_document.file_id,
            "filename": state.uploaded_document.filename,
            "file_path": state.uploaded_document.file_path,
            "extracted_text": state.uploaded_document.extracted_text,
            "validation_result": state.uploaded_document.validation_result,
            "upload_timestamp": state.uploaded_document.upload_timestamp
        }

    def get_missing_fields_for_secondary_validation(self, state: UserInteractionState) -> List[str]:
        """
        Get missing fields that need to be found in uploaded document
        
        Returns:
            List of field names for secondary validation
        """
        return [field.field_name for field in state.question_filter_state.missing_fields]

    def get_ui_data(self, state: UserInteractionState) -> Dict[str, Any]:
        """
        Prepare data for UI consumption
        
        Returns:
            Dictionary with UI-ready data
        """
        ui_data = {
            "document_id": state.question_filter_state.original_validation_state.document_id,
            "user_response": state.user_response,
            "processing_status": state.processing_status,
            "upload_timestamp": state.upload_timestamp,
            "should_proceed": self.should_proceed_to_secondary_validation(state)
        }
        
        if state.uploaded_document:
            ui_data.update({
                "uploaded_file": {
                    "file_id": state.uploaded_document.file_id,
                    "filename": state.uploaded_document.filename,
                    "file_size": state.uploaded_document.file_size,
                    "status": state.uploaded_document.status.value,
                    "upload_timestamp": state.uploaded_document.upload_timestamp
                }
            })
            
            if state.uploaded_document.status == UploadStatus.FAILED:
                ui_data["uploaded_file"]["error_message"] = state.uploaded_document.error_message
        
        return ui_data

    def generate_summary_report(self, state: UserInteractionState) -> str:
        """Generate summary report of user interaction"""
        
        report = f"""
# User Interaction Report

## 📊 Summary
- **Document ID**: {state.question_filter_state.original_validation_state.document_id}
- **User Response**: {state.user_response}
- **Processing Status**: {state.processing_status}
- **Upload Timestamp**: {state.upload_timestamp}

## 📁 Upload Information
"""
        
        if state.uploaded_document:
            report += f"""
- **File ID**: {state.uploaded_document.file_id}
- **Filename**: {state.uploaded_document.filename}
- **File Size**: {state.uploaded_document.file_size} bytes
- **Status**: {state.uploaded_document.status.value}
- **Upload Time**: {state.uploaded_document.upload_timestamp}
"""
            
            if state.uploaded_document.status == UploadStatus.FAILED:
                report += f"- **Error**: {state.uploaded_document.error_message}\n"
        
        report += f"""
## 🎯 Next Steps
- **Proceed to Secondary Validation**: {self.should_proceed_to_secondary_validation(state)}
- **Missing Fields to Find**: {len(self.get_missing_fields_for_secondary_validation(state))}

---
*Generated on: {datetime.now().isoformat()}*
"""
        
        return report

    def cleanup_uploaded_files(self, state: UserInteractionState) -> bool:
        """
        Clean up uploaded files after processing
        
        Returns:
            True if cleanup was successful
        """
        if state.uploaded_document and state.uploaded_document.file_path:
            return self._cleanup_file(Path(state.uploaded_document.file_path))
        return True


# Example usage and testing
async def test_user_interaction_agent():
    """Test the user interaction agent with sample data"""
    
    # Create sample question filter state
    from agents.question_filter_agent import QuestionFilterAgent, QuestionFilterState
    from agents.validation_agent import ValidationState, ValidationResult, FieldStatus
    
    sample_missing_fields = [
        ValidationResult(
            field_name="Seller",
            expected_value="Seller",
            status=FieldStatus.MISSING,
            reasoning="No seller information found"
        ),
        ValidationResult(
            field_name="Buyer", 
            expected_value="Buyer",
            status=FieldStatus.MISSING,
            reasoning="No buyer information found"
        )
    ]
    
    sample_validation_state = ValidationState(
        document_id="test_doc_001",
        extracted_metadata={},
        expected_fields=[],
        found_fields=[],
        missing_fields=sample_missing_fields,
        document_structure=None,
        validation_timestamp=datetime.now().isoformat()
    )
    
    # Create question filter state
    question_agent = QuestionFilterAgent()
    question_state = await question_agent.filter_questions(sample_validation_state)
    
    # Test user interaction
    agent = UserInteractionAgent()
    
    # Test user response
    state = await agent.process_user_response(question_state, "yes")
    print(f"User response processed: {state.user_response}")
    print(f"Should proceed to secondary validation: {agent.should_proceed_to_secondary_validation(state)}")
    
    return state


if __name__ == "__main__":
    asyncio.run(test_user_interaction_agent()) 