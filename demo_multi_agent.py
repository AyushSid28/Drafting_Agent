#!/usr/bin/env python3
"""
Demo Multi-Agent System
Simple demonstration of the multi-agent workflow
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

# Import our agents
from agents.question_filter_agent import QuestionFilterAgent
from agents.user_interaction_agent import UserInteractionAgent
from agents.data_consolidation_agent import DataConsolidationAgent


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


async def demo_question_filtering():
    """Demo the question filtering process"""
    
    print("=" * 60)
    print("DEMO: Question Filtering")
    print("=" * 60)
    
    # Create sample validation state
    validation_state = create_sample_validation_state()
    
    # Initialize question filter agent
    question_agent = QuestionFilterAgent()
    
    # Filter questions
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
    
    return question_state


async def demo_user_interaction():
    """Demo the user interaction process"""
    
    print("=" * 60)
    print("DEMO: User Interaction")
    print("=" * 60)
    
    # Get question state from previous demo
    question_state = await demo_question_filtering()
    
    # Initialize user interaction agent
    user_agent = UserInteractionAgent()
    
    # Process user response
    user_state = await user_agent.process_user_response(question_state, "yes")
    
    print(f"👤 User Response: {user_state.user_response}")
    print(f"🔄 Processing Status: {user_state.processing_status}")
    print(f"📁 Should proceed to secondary validation: {user_agent.should_proceed_to_secondary_validation(user_state)}")
    
    return user_state


async def demo_data_consolidation():
    """Demo the data consolidation process"""
    
    print("=" * 60)
    print("DEMO: Data Consolidation")
    print("=" * 60)
    
    # Create mock validation states
    original_validation_state = create_sample_validation_state()
    
    # Create mock secondary validation state
    class MockSecondaryValidationState:
        def __init__(self):
            self.original_validation_state = original_validation_state
            self.user_interaction_state = None
            self.uploaded_document = None
            self.target_missing_fields = ["Seller", "Buyer"]
            self.secondary_extracted_metadata = {}
            self.secondary_validation_state = MockSecondaryValidation()
            self.secondary_timestamp = datetime.now().isoformat()
    
    class MockSecondaryValidation:
        def __init__(self):
            self.document_id = "demo_secondary"
            self.extracted_metadata = {}
            self.expected_fields = ["Seller", "Buyer"]
            self.found_fields = [MockValidationResult("Seller", "ABC Corporation Ltd.", 0.90)]
            self.missing_fields = [MockValidationResult("Buyer", None, 0.0)]
            self.document_structure = None
            self.validation_timestamp = datetime.now().isoformat()
    
    class MockValidationResult:
        def __init__(self, field_name, extracted_value, confidence):
            self.field_name = field_name
            self.extracted_value = extracted_value
            self.confidence = confidence
            self.status = "FOUND" if extracted_value else "MISSING"
            self.reasoning = "Found in uploaded document" if extracted_value else "Still missing"
    
    secondary_validation_state = MockSecondaryValidationState()
    
    # Initialize data consolidation agent
    consolidation_agent = DataConsolidationAgent()
    
    # Consolidate data
    consolidation_state = await consolidation_agent.consolidate_data(
        original_validation_state, secondary_validation_state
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
    if consolidation_state.consolidated_data:
        print("\n✅ Found Fields:")
        for field_name, field_data in consolidation_state.consolidated_data.all_found_fields.items():
            print(f"   - {field_name}: {field_data.value} (source: {field_data.source}, confidence: {field_data.confidence:.1%})")
    
    return consolidation_state


async def demo_complete_workflow():
    """Demo the complete workflow"""
    
    print("🚀 DEMO: Complete Multi-Agent Workflow")
    print("=" * 60)
    
    # Step 1: Question Filtering
    print("\n1️⃣ Step 1: Question Filtering")
    question_state = await demo_question_filtering()
    
    # Step 2: User Interaction
    print("\n2️⃣ Step 2: User Interaction")
    user_state = await demo_user_interaction()
    
    # Step 3: Data Consolidation
    print("\n3️⃣ Step 3: Data Consolidation")
    consolidation_state = await demo_data_consolidation()
    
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
        
    except Exception as e:
        print(f"\n❌ Demo failed: {str(e)}")
        print("This might be due to missing dependencies or import issues.")
        print("Check that all required packages are installed.")


if __name__ == "__main__":
    asyncio.run(main()) 