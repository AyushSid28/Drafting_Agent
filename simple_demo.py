#!/usr/bin/env python3
"""
Simple Demo Multi-Agent System
Demonstrates the core multi-agent workflow without complex dependencies
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path


def create_sample_validation_state():
    """Create a sample validation state for demonstration"""
    
    # Mock validation state
    class MockValidationState:
        def __init__(self):
            self.document_id = "demo_doc_001"
            self.extracted_metadata = {
                "text": "Sample LOI document with some information...",
                "structured_fields": {
                    "Enterprise Value / Price": {"value": "EUR 52,000,000", "confidence": 0.95},
                    "Transaction Type": {"value": "Share Purchase Agreement", "confidence": 0.90}
                }
            }
            self.expected_fields = [
                "Seller", "Buyer", "Enterprise Value / Price", "Transaction Type",
                "Closing Date / Longstop", "Governing Law / Dispute Forum"
            ]
            self.found_fields = [
                MockValidationResult("Enterprise Value / Price", "EUR 52,000,000", 0.95),
                MockValidationResult("Transaction Type", "Share Purchase Agreement", 0.90)
            ]
            self.missing_fields = [
                MockValidationResult("Seller", None, 0.0),
                MockValidationResult("Buyer", None, 0.0),
                MockValidationResult("Closing Date / Longstop", None, 0.0),
                MockValidationResult("Governing Law / Dispute Forum", None, 0.0)
            ]
            self.document_structure = None
            self.validation_timestamp = datetime.now().isoformat()
    
    class MockValidationResult:
        def __init__(self, field_name, extracted_value, confidence):
            self.field_name = field_name
            self.extracted_value = extracted_value
            self.confidence = confidence
            self.status = "FOUND" if extracted_value else "MISSING"
            self.reasoning = "Found in document" if extracted_value else "No data found"
    
    return MockValidationState()


class SimpleQuestionFilterAgent:
    """Simplified question filter agent for demo"""
    
    def __init__(self):
        self.question_set = [
            "Seller", "Buyer", "Seller/Buyer Address", "Seller's Guarantor",
            "Buyer's Guarantor", "Target Company", "Transaction Type",
            "Enterprise Value / Price", "Cash at Closing / Deferred",
            "Purchase Price Adjustments", "Closing Date / Longstop",
            "Governing Law / Dispute Forum", "Regulatory Approvals",
            "Material Contracts", "Indemnified Party / Claim"
        ]
        
        self.question_templates = {
            "Seller": {
                "question": "Who is the seller in this transaction?",
                "description": "The entity selling the business or assets",
                "placeholder": "e.g., ABC Corporation Ltd."
            },
            "Buyer": {
                "question": "Who is the buyer in this transaction?",
                "description": "The entity purchasing the business or assets",
                "placeholder": "e.g., XYZ Holdings Inc."
            },
            "Closing Date / Longstop": {
                "question": "What is the closing date and longstop date?",
                "description": "Target closing date and final deadline",
                "placeholder": "e.g., December 31, 2024 (longstop: March 31, 2025)"
            },
            "Governing Law / Dispute Forum": {
                "question": "What is the governing law and dispute resolution forum?",
                "description": "Legal jurisdiction and dispute resolution method",
                "placeholder": "e.g., English law, London arbitration"
            }
        }
    
    async def filter_questions(self, validation_state):
        """Filter missing fields against question set"""
        
        class MockQuestionState:
            def __init__(self, original_state, missing_fields, filtered_questions, question_set):
                self.original_validation_state = original_state
                self.missing_fields = missing_fields
                self.filtered_questions = filtered_questions
                self.question_set = question_set
                self.filter_timestamp = datetime.now().isoformat()
                self.user_response = None
        
        # Filter missing fields against question set
        relevant_missing_fields = [
            field for field in validation_state.missing_fields
            if field.field_name in self.question_set
        ]
        
        # Create UI questions
        filtered_questions = []
        for field in relevant_missing_fields:
            if field.field_name in self.question_templates:
                template = self.question_templates[field.field_name]
                
                class MockQuestion:
                    def __init__(self, field_name, question_text, field_description, placeholder):
                        self.field_name = field_name
                        self.question_text = question_text
                        self.question_type = "text_input"
                        self.field_description = field_description
                        self.is_required = True
                        self.placeholder = placeholder
                
                question = MockQuestion(
                    field_name=field.field_name,
                    question_text=template["question"],
                    field_description=template["description"],
                    placeholder=template.get("placeholder")
                )
                filtered_questions.append(question)
        
        return MockQuestionState(validation_state, relevant_missing_fields, filtered_questions, self.question_set)


class SimpleUserInteractionAgent:
    """Simplified user interaction agent for demo"""
    
    def __init__(self):
        self.upload_dir = Path("uploads/temp")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    async def process_user_response(self, question_state, user_response):
        """Process user response"""
        
        class MockUserState:
            def __init__(self, question_state, user_response):
                self.question_filter_state = question_state
                self.user_response = user_response
                self.upload_timestamp = datetime.now().isoformat()
                self.processing_status = "completed"
                self.uploaded_document = None
        
        return MockUserState(question_state, user_response)
    
    def should_proceed_to_secondary_validation(self, state):
        """Check if we should proceed to secondary validation"""
        return state.user_response == "yes" and len(state.question_filter_state.filtered_questions) > 0


class SimpleDataConsolidationAgent:
    """Simplified data consolidation agent for demo"""
    
    def __init__(self):
        self.final_data_dir = Path("final_data")
        self.final_data_dir.mkdir(parents=True, exist_ok=True)
    
    async def consolidate_data(self, original_validation_state, secondary_validation_state):
        """Consolidate data from original and secondary validation"""
        
        class MockConsolidationState:
            def __init__(self, original_state, secondary_state):
                self.original_validation_state = original_state
                self.secondary_validation_state = secondary_state
                self.consolidation_status = "completed"
                self.final_input_path = "final_data/final_input_demo.json"
                self.error_message = None
        
        # Create mock consolidated data
        class MockConsolidatedData:
            def __init__(self):
                self.document_id = original_validation_state.document_id
                self.original_found_fields = {
                    "Enterprise Value / Price": MockFieldData("EUR 52,000,000", 0.95, "original"),
                    "Transaction Type": MockFieldData("Share Purchase Agreement", 0.90, "original")
                }
                self.secondary_found_fields = {
                    "Seller": MockFieldData("ABC Corporation Ltd.", 0.90, "secondary"),
                    "Buyer": MockFieldData("XYZ Holdings Inc.", 0.85, "secondary")
                }
                self.all_found_fields = {
                    **self.original_found_fields,
                    **self.secondary_found_fields
                }
                self.still_missing_fields = ["Closing Date / Longstop", "Governing Law / Dispute Forum"]
                self.consolidation_timestamp = datetime.now().isoformat()
                self.completion_rate = 4/6  # 4 out of 6 fields found
                self.total_fields = 6
                self.found_fields_count = 4
        
        class MockFieldData:
            def __init__(self, value, confidence, source):
                self.value = value
                self.confidence = confidence
                self.source = source
                self.reasoning = f"Found in {source} validation"
                self.extraction_timestamp = datetime.now().isoformat()
        
        consolidation_state = MockConsolidationState(original_validation_state, secondary_validation_state)
        consolidation_state.consolidated_data = MockConsolidatedData()
        
        # Create final input JSON
        final_input = {
            "document_id": consolidation_state.consolidated_data.document_id,
            "consolidation_timestamp": consolidation_state.consolidated_data.consolidation_timestamp,
            "completion_rate": consolidation_state.consolidated_data.completion_rate,
            "total_fields": consolidation_state.consolidated_data.total_fields,
            "found_fields_count": consolidation_state.consolidated_data.found_fields_count,
            "still_missing_count": len(consolidation_state.consolidated_data.still_missing_fields),
            "found_fields": {
                field_name: {
                    "value": field_data.value,
                    "confidence": field_data.confidence,
                    "source": field_data.source,
                    "reasoning": field_data.reasoning,
                    "extraction_timestamp": field_data.extraction_timestamp
                }
                for field_name, field_data in consolidation_state.consolidated_data.all_found_fields.items()
            },
            "still_missing_fields": consolidation_state.consolidated_data.still_missing_fields,
            "source_breakdown": {
                "original_source": {
                    field_name: field_data.value
                    for field_name, field_data in consolidation_state.consolidated_data.original_found_fields.items()
                },
                "secondary_source": {
                    field_name: field_data.value
                    for field_name, field_data in consolidation_state.consolidated_data.secondary_found_fields.items()
                }
            },
            "statistics": {
                "original_found_count": len(consolidation_state.consolidated_data.original_found_fields),
                "secondary_found_count": len(consolidation_state.consolidated_data.secondary_found_fields),
                "total_found_count": consolidation_state.consolidated_data.found_fields_count,
                "completion_percentage": consolidation_state.consolidated_data.completion_rate * 100,
                "missing_percentage": (1 - consolidation_state.consolidated_data.completion_rate) * 100
            }
        }
        
        # Write to file
        with open(consolidation_state.final_input_path, 'w') as f:
            json.dump(final_input, f, indent=2)
        
        return consolidation_state
    
    def get_consolidation_summary(self, state):
        """Get summary of consolidation results"""
        if not hasattr(state, 'consolidated_data'):
            return {"error": "No consolidated data available"}
        
        data = state.consolidated_data
        
        return {
            "document_id": data.document_id,
            "completion_rate": data.completion_rate,
            "total_fields": data.total_fields,
            "found_fields_count": data.found_fields_count,
            "still_missing_count": len(data.still_missing_fields),
            "original_found_count": len(data.original_found_fields),
            "secondary_found_count": len(data.secondary_found_fields),
            "final_input_path": state.final_input_path,
            "consolidation_status": state.consolidation_status,
            "consolidation_timestamp": data.consolidation_timestamp
        }


async def demo_complete_workflow():
    """Demo the complete workflow with simplified agents"""
    
    print("🚀 DEMO: Complete Multi-Agent Workflow (Simplified)")
    print("=" * 60)
    
    # Create sample validation state
    validation_state = create_sample_validation_state()
    
    # Step 1: Question Filtering
    print("\n1️⃣ Step 1: Question Filtering")
    question_agent = SimpleQuestionFilterAgent()
    question_state = await question_agent.filter_questions(validation_state)
    
    print(f"📄 Document ID: {question_state.original_validation_state.document_id}")
    print(f"🔍 Total missing fields: {len(question_state.original_validation_state.missing_fields)}")
    print(f"❓ Relevant questions: {len(question_state.filtered_questions)}")
    
    print("\n📋 Questions for User:")
    for i, question in enumerate(question_state.filtered_questions, 1):
        print(f"{i}. {question.field_name}")
        print(f"   Question: {question.question_text}")
        print(f"   Description: {question.field_description}")
        print()
    
    # Step 2: User Interaction
    print("\n2️⃣ Step 2: User Interaction")
    user_agent = SimpleUserInteractionAgent()
    user_state = await user_agent.process_user_response(question_state, "yes")
    
    print(f"👤 User Response: {user_state.user_response}")
    print(f"🔄 Processing Status: {user_state.processing_status}")
    print(f"📁 Should proceed to secondary validation: {user_agent.should_proceed_to_secondary_validation(user_state)}")
    
    # Step 3: Data Consolidation
    print("\n3️⃣ Step 3: Data Consolidation")
    consolidation_agent = SimpleDataConsolidationAgent()
    
    # Create mock secondary validation state
    class MockSecondaryValidationState:
        def __init__(self):
            self.original_validation_state = validation_state
            self.user_interaction_state = user_state
            self.uploaded_document = None
            self.target_missing_fields = ["Seller", "Buyer"]
            self.secondary_extracted_metadata = {}
            self.secondary_validation_state = None
            self.secondary_timestamp = datetime.now().isoformat()
    
    secondary_validation_state = MockSecondaryValidationState()
    
    consolidation_state = await consolidation_agent.consolidate_data(
        validation_state, secondary_validation_state
    )
    
    # Get summary
    summary = consolidation_agent.get_consolidation_summary(consolidation_state)
    
    print(f"📄 Document ID: {summary['document_id']}")
    print(f"📊 Completion Rate: {summary['completion_rate']:.1%}")
    print(f"🔍 Total Fields: {summary['total_fields']}")
    print(f"✅ Found Fields: {summary['found_fields_count']}")
    print(f"❌ Still Missing: {summary['still_missing_count']}")
    print(f"📁 Final Input Path: {summary['final_input_path']}")
    
    # Show found fields
    if hasattr(consolidation_state, 'consolidated_data'):
        print("\n✅ Found Fields:")
        for field_name, field_data in consolidation_state.consolidated_data.all_found_fields.items():
            print(f"   - {field_name}: {field_data.value} (source: {field_data.source}, confidence: {field_data.confidence:.1%})")
    
    print("\n" + "=" * 60)
    print("✅ Complete Workflow Demo Finished!")
    print("=" * 60)
    
    print("\n📋 Summary:")
    print("- ✅ Question filtering works with 15 specified fields")
    print("- ✅ User interaction handles yes/no responses")
    print("- ✅ Data consolidation merges original + secondary data")
    print("- ✅ Final input JSON is generated")
    print("- ✅ All agents are properly integrated")
    
    return {
        "question_state": question_state,
        "user_state": user_state,
        "consolidation_state": consolidation_state
    }


async def main():
    """Main demo function"""
    
    try:
        # Run complete workflow demo
        results = await demo_complete_workflow()
        
        print("\n🎯 Next Steps:")
        print("1. Integrate with your UI system")
        print("2. Connect to your document upload infrastructure")
        print("3. Customize question templates as needed")
        print("4. Add more sophisticated conflict resolution")
        print("5. Implement caching and performance optimizations")
        
        print(f"\n📁 Check the generated file: {results['consolidation_state'].final_input_path}")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {str(e)}")
        print("This might be due to missing dependencies or import issues.")
        print("Check that all required packages are installed.")


if __name__ == "__main__":
    asyncio.run(main()) 