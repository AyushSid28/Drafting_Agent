#!/usr/bin/env python3
"""
Question Filter Agent for Legal Document Processing
Filters missing fields against question set and prepares UI questions
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel, Field

from base_agent import BaseAgent
from agents.validation_agent import ValidationState, ValidationResult, FieldStatus


class QuestionType(Enum):
    """Type of question for UI display"""
    TEXT_INPUT = "text_input"
    DOCUMENT_UPLOAD = "document_upload"
    MULTIPLE_CHOICE = "multiple_choice"


class UIQuestion(BaseModel):
    """Question prepared for UI display"""
    field_name: str
    question_text: str
    question_type: QuestionType
    field_description: str
    is_required: bool = True
    placeholder: Optional[str] = None
    options: Optional[List[str]] = None


class QuestionFilterState(BaseModel):
    """State for question filtering process"""
    original_validation_state: ValidationState
    missing_fields: List[ValidationResult]
    filtered_questions: List[UIQuestion]
    question_set: List[str]
    filter_timestamp: str
    user_response: Optional[str] = None  # "yes" or "no"


class QuestionFilterAgent(BaseAgent):
    """
    Question Filter Agent for Legal Document Processing
    
    Responsibilities:
    1. Filter missing fields against provided question set
    2. Prepare UI-friendly questions for user interaction
    3. Handle user response (yes/no for answering questions)
    4. Prepare data for document upload flow
    """
    
    def __init__(self):
        super().__init__("question_filter_agent")
        self.logger = logging.getLogger(f"{__name__}.QuestionFilterAgent")
        
        # Define the question set (the 15 fields you specified)
        self.question_set = [
            "Seller",
            "Buyer", 
            "Seller/Buyer Address",
            "Seller's Guarantor",
            "Buyer's Guarantor",
            "Target Company",
            "Transaction Type",
            "Enterprise Value / Price",
            "Cash at Closing / Deferred",
            "Purchase Price Adjustments",
            "Closing Date / Longstop",
            "Governing Law / Dispute Forum",
            "Regulatory Approvals",
            "Material Contracts",
            "Indemnified Party / Claim"
        ]
        
        # Question templates for UI display
        self.question_templates = {
            "Seller": {
                "question": "Who is the seller in this transaction?",
                "description": "The entity selling the business or assets",
                "placeholder": "e.g., ABC Corporation Ltd.",
                "type": QuestionType.TEXT_INPUT
            },
            "Buyer": {
                "question": "Who is the buyer in this transaction?",
                "description": "The entity purchasing the business or assets",
                "placeholder": "e.g., XYZ Holdings Inc.",
                "type": QuestionType.TEXT_INPUT
            },
            "Seller/Buyer Address": {
                "question": "What are the addresses of the seller and buyer?",
                "description": "Legal addresses for both parties",
                "placeholder": "e.g., 123 Business St, City, Country",
                "type": QuestionType.TEXT_INPUT
            },
            "Seller's Guarantor": {
                "question": "Who is the seller's guarantor (if any)?",
                "description": "Entity guaranteeing seller's obligations",
                "placeholder": "e.g., Parent Company Ltd.",
                "type": QuestionType.TEXT_INPUT
            },
            "Buyer's Guarantor": {
                "question": "Who is the buyer's guarantor (if any)?",
                "description": "Entity guaranteeing buyer's obligations",
                "placeholder": "e.g., Buyer Parent Corp.",
                "type": QuestionType.TEXT_INPUT
            },
            "Target Company": {
                "question": "What is the target company being acquired?",
                "description": "The company whose shares/assets are being sold",
                "placeholder": "e.g., Target Business Ltd.",
                "type": QuestionType.TEXT_INPUT
            },
            "Transaction Type": {
                "question": "What type of transaction is this?",
                "description": "The structure of the acquisition",
                "placeholder": "e.g., Share Purchase, Asset Purchase, Merger",
                "type": QuestionType.TEXT_INPUT
            },
            "Enterprise Value / Price": {
                "question": "What is the enterprise value or purchase price?",
                "description": "Total consideration for the transaction",
                "placeholder": "e.g., $10,000,000 USD",
                "type": QuestionType.TEXT_INPUT
            },
            "Cash at Closing / Deferred": {
                "question": "What is the cash at closing vs deferred consideration?",
                "description": "Payment structure and timing",
                "placeholder": "e.g., $8M at closing, $2M deferred",
                "type": QuestionType.TEXT_INPUT
            },
            "Purchase Price Adjustments": {
                "question": "What purchase price adjustments apply?",
                "description": "Adjustments for working capital, debt, etc.",
                "placeholder": "e.g., Net debt adjustment, working capital true-up",
                "type": QuestionType.TEXT_INPUT
            },
            "Closing Date / Longstop": {
                "question": "What is the closing date and longstop date?",
                "description": "Target closing date and final deadline",
                "placeholder": "e.g., December 31, 2024 (longstop: March 31, 2025)",
                "type": QuestionType.TEXT_INPUT
            },
            "Governing Law / Dispute Forum": {
                "question": "What is the governing law and dispute resolution forum?",
                "description": "Legal jurisdiction and dispute resolution method",
                "placeholder": "e.g., English law, London arbitration",
                "type": QuestionType.TEXT_INPUT
            },
            "Regulatory Approvals": {
                "question": "What regulatory approvals are required?",
                "description": "Required regulatory consents and approvals",
                "placeholder": "e.g., Competition authority, sector regulator",
                "type": QuestionType.TEXT_INPUT
            },
            "Material Contracts": {
                "question": "What material contracts are included/excluded?",
                "description": "Key contracts that transfer with the business",
                "placeholder": "e.g., Customer contracts, supplier agreements",
                "type": QuestionType.TEXT_INPUT
            },
            "Indemnified Party / Claim": {
                "question": "Who are the indemnified parties and what claims are covered?",
                "description": "Indemnification structure and coverage",
                "placeholder": "e.g., Buyer indemnified for pre-closing tax claims",
                "type": QuestionType.TEXT_INPUT
            }
        }

    async def filter_questions(self, validation_state: ValidationState) -> QuestionFilterState:
        """
        Filter missing fields against question set and prepare UI questions
        
        Args:
            validation_state: Original validation state with found/missing fields
            
        Returns:
            QuestionFilterState with filtered questions for UI
        """
        self.logger.info(f"Starting question filtering for document {validation_state.document_id}")
        
        # Initialize state
        state = QuestionFilterState(
            original_validation_state=validation_state,
            missing_fields=validation_state.missing_fields,
            filtered_questions=[],
            question_set=self.question_set,
            filter_timestamp=datetime.now().isoformat()
        )
        
        try:
            # Step 1: Filter missing fields against question set
            missing_field_names = [field.field_name for field in validation_state.missing_fields]
            relevant_missing_fields = [field for field in validation_state.missing_fields 
                                    if field.field_name in self.question_set]
            
            self.logger.info(f"Found {len(relevant_missing_fields)} missing fields that match question set")
            
            # Step 2: Create UI questions for relevant missing fields
            filtered_questions = []
            for field in relevant_missing_fields:
                if field.field_name in self.question_templates:
                    template = self.question_templates[field.field_name]
                    
                    question = UIQuestion(
                        field_name=field.field_name,
                        question_text=template["question"],
                        question_type=template["type"],
                        field_description=template["description"],
                        placeholder=template.get("placeholder"),
                        options=template.get("options")
                    )
                    filtered_questions.append(question)
            
            state.filtered_questions = filtered_questions
            state.missing_fields = relevant_missing_fields
            
            self.logger.info(f"Generated {len(filtered_questions)} UI questions")
            return state
            
        except Exception as e:
            self.logger.error(f"Question filtering failed: {str(e)}")
            raise

    async def process_user_response(self, state: QuestionFilterState, user_response: str) -> QuestionFilterState:
        """
        Process user response to whether they want to answer questions
        
        Args:
            state: Current question filter state
            user_response: "yes" or "no"
            
        Returns:
            Updated state with user response
        """
        if user_response.lower() not in ["yes", "no"]:
            raise ValueError("User response must be 'yes' or 'no'")
        
        state.user_response = user_response.lower()
        self.logger.info(f"User response: {user_response}")
        
        return state

    def get_ui_data(self, state: QuestionFilterState) -> Dict[str, Any]:
        """
        Prepare data for UI consumption
        
        Returns:
            Dictionary with UI-ready data
        """
        return {
            "document_id": state.original_validation_state.document_id,
            "total_missing_fields": len(state.original_validation_state.missing_fields),
            "relevant_missing_fields": len(state.filtered_questions),
            "questions": [
                {
                    "field_name": q.field_name,
                    "question_text": q.question_text,
                    "question_type": q.question_type.value,
                    "field_description": q.field_description,
                    "is_required": q.is_required,
                    "placeholder": q.placeholder,
                    "options": q.options
                }
                for q in state.filtered_questions
            ],
            "user_response": state.user_response,
            "filter_timestamp": state.filter_timestamp
        }

    def should_proceed_with_upload(self, state: QuestionFilterState) -> bool:
        """
        Determine if we should proceed with document upload flow
        
        Returns:
            True if user wants to answer questions and there are relevant questions
        """
        return (state.user_response == "yes" and 
                len(state.filtered_questions) > 0)

    def get_missing_fields_for_secondary_validation(self, state: QuestionFilterState) -> List[str]:
        """
        Get list of field names for secondary validation
        
        Returns:
            List of field names that need to be found in uploaded document
        """
        return [field.field_name for field in state.missing_fields]

    def generate_summary_report(self, state: QuestionFilterState) -> str:
        """Generate summary report of question filtering"""
        
        report = f"""
# Question Filter Report

## 📊 Summary
- **Document ID**: {state.original_validation_state.document_id}
- **Total Missing Fields**: {len(state.original_validation_state.missing_fields)}
- **Relevant Missing Fields**: {len(state.filtered_questions)}
- **Question Set Coverage**: {len(state.filtered_questions)}/{len(self.question_set)} fields

## ❓ Questions for User
"""
        
        for i, question in enumerate(state.filtered_questions, 1):
            report += f"""
### {i}. {question.field_name}
- **Question**: {question.question_text}
- **Description**: {question.field_description}
- **Type**: {question.question_type.value}
"""
        
        if state.user_response:
            report += f"""
## 👤 User Response
- **Response**: {state.user_response}
- **Proceed with Upload**: {self.should_proceed_with_upload(state)}
"""
        
        report += f"""
---
*Generated on: {state.filter_timestamp}*
"""
        
        return report


# Example usage and testing
async def test_question_filter_agent():
    """Test the question filter agent with sample validation state"""
    
    # Create sample validation state
    from agents.validation_agent import ValidationResult, FieldStatus
    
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
        ),
        ValidationResult(
            field_name="Enterprise Value / Price",
            expected_value="Enterprise Value / Price", 
            status=FieldStatus.MISSING,
            reasoning="No price information found"
        ),
        ValidationResult(
            field_name="Some Other Field",
            expected_value="Some Other Field",
            status=FieldStatus.MISSING,
            reasoning="This field is not in question set"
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
    
    # Test question filtering
    agent = QuestionFilterAgent()
    state = await agent.filter_questions(sample_validation_state)
    
    print("Question Filter Results:")
    print(f"Total missing fields: {len(sample_missing_fields)}")
    print(f"Relevant missing fields: {len(state.filtered_questions)}")
    print(f"Questions generated: {len(state.filtered_questions)}")
    
    # Test user response
    state = await agent.process_user_response(state, "yes")
    print(f"Should proceed with upload: {agent.should_proceed_with_upload(state)}")
    
    return state


if __name__ == "__main__":
    asyncio.run(test_question_filter_agent()) 