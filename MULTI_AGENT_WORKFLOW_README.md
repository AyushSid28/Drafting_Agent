# Multi-Agent Workflow System for Legal Document Processing

## 🎯 Overview

This system implements a sophisticated multi-agent workflow for legal document validation and data completion. It extends the existing validation system with user interaction capabilities, allowing users to provide additional information for missing fields through document uploads.

## 🏗️ Architecture

### **Multi-Agent System Components:**

1. **ValidationAgent** (existing) - Initial field extraction and validation
2. **QuestionFilterAgent** (new) - Filters missing fields against question set
3. **UserInteractionAgent** (new) - Handles user responses and document uploads
4. **SecondaryValidationAgent** (new) - Extracts data from uploaded documents
5. **DataConsolidationAgent** (new) - Merges data and creates final_input.json
6. **MultiAgentOrchestrator** (new) - Coordinates the complete workflow

## 📋 Question Set (15 Fields)

The system focuses on these specific fields for user interaction:

1. **Seller**
2. **Buyer**
3. **Seller/Buyer Address**
4. **Seller's Guarantor**
5. **Buyer's Guarantor**
6. **Target Company**
7. **Transaction Type**
8. **Enterprise Value / Price**
9. **Cash at Closing / Deferred**
10. **Purchase Price Adjustments**
11. **Closing Date / Longstop**
12. **Governing Law / Dispute Forum**
13. **Regulatory Approvals**
14. **Material Contracts**
15. **Indemnified Party / Claim**

## 🔄 Complete Workflow

```
Original Document → ValidationAgent → QuestionFilterAgent → UserInteractionAgent → 
SecondaryValidationAgent → DataConsolidationAgent → final_input.json
```

### **Step-by-Step Process:**

1. **Initial Validation**: Extract and validate 33 expected fields from original document
2. **Question Filtering**: Filter missing fields against the 15-question set
3. **User Interaction**: Ask user if they want to answer questions
4. **Document Upload**: If yes, process uploaded document
5. **Secondary Validation**: Extract missing field data from uploaded document
6. **Data Consolidation**: Merge original + secondary data → final_input.json

## 📁 File Structure

```
drafting/
├── agents/
│   ├── validation_agent.py (existing)
│   ├── question_filter_agent.py (new)
│   ├── user_interaction_agent.py (new)
│   ├── secondary_validation_agent.py (new)
│   └── data_consolidation_agent.py (new)
├── services/
│   └── document_processor.py (existing)
├── final_data/
│   └── final_input_*.json (generated)
├── uploads/
│   └── temp/ (temporary uploads)
├── multi_agent_orchestrator.py (new)
└── test_multi_agent_workflow.py (new)
```

## 🚀 Usage

### **Basic Usage:**

```python
from multi_agent_orchestrator import MultiAgentOrchestrator

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator()

# Run complete workflow
state = await orchestrator.run_complete_workflow(
    document_id="doc_001",
    extracted_metadata=extracted_metadata,
    user_response="yes",  # or "no"
    uploaded_file=uploaded_file  # optional
)

# Get results
summary = orchestrator.get_workflow_summary(state)
final_data = orchestrator.get_final_input_data(state)
```

### **Individual Agent Usage:**

```python
# Question Filtering
from agents.question_filter_agent import QuestionFilterAgent
question_agent = QuestionFilterAgent()
question_state = await question_agent.filter_questions(validation_state)

# User Interaction
from agents.user_interaction_agent import UserInteractionAgent
user_agent = UserInteractionAgent()
user_state = await user_agent.process_user_response(question_state, "yes")

# Secondary Validation
from agents.secondary_validation_agent import SecondaryValidationAgent
secondary_agent = SecondaryValidationAgent()
secondary_state = await secondary_agent.validate_uploaded_document(
    user_state, original_validation_state
)

# Data Consolidation
from agents.data_consolidation_agent import DataConsolidationAgent
consolidation_agent = DataConsolidationAgent()
consolidation_state = await consolidation_agent.consolidate_data(
    original_validation_state, secondary_validation_state
)
```

## 📊 Output Structure

### **final_input.json Structure:**

```json
{
  "document_id": "doc_001",
  "consolidation_timestamp": "2024-01-15T10:30:00",
  "completion_rate": 0.85,
  "total_fields": 33,
  "found_fields_count": 28,
  "still_missing_count": 5,
  "found_fields": {
    "Seller": {
      "value": "ABC Corporation Ltd.",
      "confidence": 0.95,
      "source": "secondary",
      "reasoning": "Found in uploaded document",
      "extraction_timestamp": "2024-01-15T10:25:00"
    }
  },
  "still_missing_fields": ["Some Field", "Another Field"],
  "source_breakdown": {
    "original_source": {
      "Enterprise Value / Price": "EUR 52,000,000"
    },
    "secondary_source": {
      "Seller": "ABC Corporation Ltd."
    }
  },
  "statistics": {
    "original_found_count": 20,
    "secondary_found_count": 8,
    "total_found_count": 28,
    "completion_percentage": 85.0,
    "missing_percentage": 15.0
  }
}
```

## 🧪 Testing

### **Run Complete Test Suite:**

```bash
cd drafting
python test_multi_agent_workflow.py
```

### **Test Individual Components:**

```bash
# Test question filtering
python -c "import asyncio; from agents.question_filter_agent import test_question_filter_agent; asyncio.run(test_question_filter_agent())"

# Test user interaction
python -c "import asyncio; from agents.user_interaction_agent import test_user_interaction_agent; asyncio.run(test_user_interaction_agent())"

# Test secondary validation
python -c "import asyncio; from agents.secondary_validation_agent import test_secondary_validation_agent; asyncio.run(test_secondary_validation_agent())"

# Test data consolidation
python -c "import asyncio; from agents.data_consolidation_agent import test_data_consolidation_agent; asyncio.run(test_data_consolidation_agent())"
```

## 🔧 Configuration

### **Question Templates:**

Edit `question_templates` in `QuestionFilterAgent` to customize questions:

```python
self.question_templates = {
    "Seller": {
        "question": "Who is the seller in this transaction?",
        "description": "The entity selling the business or assets",
        "placeholder": "e.g., ABC Corporation Ltd.",
        "type": QuestionType.TEXT_INPUT
    }
    # ... more templates
}
```

### **File Upload Settings:**

Configure in `UserInteractionAgent`:

```python
self.max_file_size = 10 * 1024 * 1024  # 10MB
self.upload_dir = Path("uploads/temp")
```

### **Validation Confidence Thresholds:**

Adjust in `ValidationAgent` and `SecondaryValidationAgent`:

```python
MIN_CONFIDENCE = 0.7
HIGH_CONFIDENCE = 0.9
```

## 🔍 Key Features

### **Semantic Awareness:**
- Advanced LLM-based semantic mapping
- Contextual understanding of legal entities
- Pattern recognition for financial terms, dates, jurisdictions

### **Conflict Resolution:**
- Confidence-based field selection
- Source tracking (original vs secondary)
- Detailed reasoning for all decisions

### **Error Handling:**
- Comprehensive error catching and logging
- Graceful degradation when services fail
- Automatic cleanup of temporary files

### **Reporting:**
- Detailed workflow reports
- Progress tracking at each stage
- Statistics and completion rates

## 🔗 Integration Points

### **With Existing System:**
- Uses existing `ValidationAgent` for initial validation
- Integrates with `document_processor.py` for file handling
- Compatible with existing extraction results

### **With UI:**
- Provides UI-ready data structures
- Supports async/await for non-blocking operations
- Returns structured responses for frontend consumption

### **With Document Storage:**
- Temporary file management in `uploads/temp/`
- Final output in `final_data/` directory
- Automatic cleanup of temporary files

## 📈 Performance Considerations

### **Optimization Strategies:**
- Async/await for non-blocking operations
- LLM service caching
- Batch processing for multiple documents
- Memory-efficient file handling

### **Scalability:**
- Modular agent architecture
- Independent agent testing
- Configurable confidence thresholds
- Extensible question set

## 🛠️ Troubleshooting

### **Common Issues:**

1. **Import Errors**: Ensure all dependencies are installed
2. **File Upload Failures**: Check file size and format restrictions
3. **LLM Service Errors**: Verify API keys and service availability
4. **Memory Issues**: Monitor file sizes and cleanup processes

### **Debug Mode:**

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Next Steps

### **Immediate:**
1. Integrate with your UI system
2. Connect to your document upload infrastructure
3. Customize question templates for your use case
4. Add more sophisticated conflict resolution

### **Future Enhancements:**
1. Add support for multiple document uploads
2. Implement caching for LLM responses
3. Add more question types (multiple choice, file upload)
4. Create admin interface for question management
5. Add support for different document types

## 📚 API Reference

### **MultiAgentOrchestrator:**

```python
class MultiAgentOrchestrator:
    async def run_complete_workflow(
        self, 
        document_id: str, 
        extracted_metadata: Dict[str, Any],
        user_response: str = "no",
        uploaded_file: Optional[Dict[str, Any]] = None
    ) -> WorkflowState
    
    def get_workflow_summary(self, state: WorkflowState) -> Dict[str, Any]
    def generate_workflow_report(self, state: WorkflowState) -> str
    def get_final_input_data(self, state: WorkflowState) -> Optional[Dict[str, Any]]
    def cleanup_workflow(self, state: WorkflowState) -> bool
```

### **Individual Agents:**

Each agent provides:
- Main processing method
- State management
- Summary generation
- Error handling
- Testing capabilities

## 🤝 Contributing

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation for any changes
4. Ensure backward compatibility
5. Add proper error handling and logging

---

**Built with ❤️ for legal document processing excellence** 