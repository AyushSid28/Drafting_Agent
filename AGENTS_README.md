# Multi-Agent Legal Document Processing System

## 🤖 Agent Architecture Overview

This system implements a sophisticated multi-agent architecture for legal document processing, specifically designed for Share Purchase Agreement (SPA) and Letter of Intent (LOI) validation and data extraction. The system uses 6 specialized agents working in coordination to achieve comprehensive document analysis and data population.

## 📋 Agent Directory Structure
```
agents/
├── base_agent.py                    # Base agent class with common functionality
├── extraction_agent.py              # Initial metadata extraction
├── validation_agent.py              # Field mapping and validation
├── question_filter_agent.py         # Missing field filtering
├── user_interaction_agent.py        # User response handling
├── secondary_validation_agent.py    # Secondary document processing
└── data_consolidation_agent.py     # Final data merging
```

## 🔧 Individual Agent Details

### 1. **ExtractionAgent** (`extraction_agent.py`)
**Purpose**: Initial metadata extraction from uploaded documents

**Key Responsibilities**:
- Process multiple document formats (PDF, DOCX, TXT)
- Extract structured fields using LLM
- Identify legal entities, financial terms, and key information
- Generate confidence scores for extracted data
- Handle document preprocessing and text extraction

**Core Methods**:
- `process(extraction_state)`: Main extraction workflow
- `_extract_metadata_from_document()`: LLM-based extraction
- `_process_document_content()`: Document processing

**Output**: `ExtractionState` with `extracted_contents` containing structured metadata

**Technologies Used**:
- PyMuPDF for PDF processing
- OpenAI GPT for structured extraction
- spaCy for entity recognition
- Pydantic for data validation

---

### 2. **ValidationAgent** (`validation_agent.py`)
**Purpose**: Map extracted metadata to expected legal fields and validate completeness

**Key Responsibilities**:
- Map extracted data to 33 expected LOI fields
- Use semantic awareness for intelligent mapping
- Implement Named Entity Recognition (NER)
- Generate validation reports with found/missing fields
- Provide reasoning for each field mapping

**Core Methods**:
- `validate_document(metadata, session_id)`: Main validation workflow
- `_map_entities_to_fields()`: Field mapping logic
- `_validate_field_completeness()`: Completeness checking

**Expected Fields** (33 total):
- Seller, Buyer, Target Company
- Enterprise Value / Price, Net Debt & Working Capital
- Closing Date / Longstop, Governing Law / Dispute Forum
- Material Contracts, Regulatory Approvals
- And 23 additional legal fields...

**Technologies Used**:
- LLM semantic mapping
- spaCy NER for entity extraction
- Jinja2 for report generation
- Confidence scoring (0.0-1.0)

---

### 3. **QuestionFilterAgent** (`question_filter_agent.py`)
**Purpose**: Filter missing fields and generate user-friendly questions

**Key Responsibilities**:
- Filter missing fields against predefined question set
- Generate UI-friendly questions for missing fields
- Prepare questions for user interaction
- Handle question types (text_input, dropdown, etc.)

**Question Set** (15 specific fields):
- Seller's Guarantor, Buyer's Guarantor
- Target Company, Cash at Closing / Deferred
- Purchase Price Adjustments, Material Contracts
- Indemnified Party / Claim, Regulatory Approvals
- And 7 additional critical fields...

**Core Methods**:
- `filter_questions(validation_state)`: Main filtering workflow
- `_generate_ui_questions()`: Question generation
- `_is_field_in_question_set()`: Field filtering

**Output**: `QuestionFilterState` with filtered questions ready for UI

---

### 4. **UserInteractionAgent** (`user_interaction_agent.py`)
**Purpose**: Handle user responses and manage secondary document uploads

**Key Responsibilities**:
- Process user "yes/no" responses to questions
- Handle secondary document uploads
- Manage temporary file storage
- Track user interaction state
- Prepare data for secondary validation

**Core Methods**:
- `process_user_response(question_filter_state, user_response)`: Handle user input
- `process_document_upload(uploaded_file)`: Handle file uploads
- `get_missing_fields_for_secondary_validation()`: Prepare target fields

**File Management**:
- Temporary storage in `uploads/temp/`
- File validation and preprocessing
- Cleanup of temporary files

---

### 5. **SecondaryValidationAgent** (`secondary_validation_agent.py`)
**Purpose**: Process secondary documents to find previously missing fields

**Key Responsibilities**:
- Extract metadata from secondary documents
- Map data specifically to previously missing fields
- Use same validation logic as primary validation
- Generate secondary validation results
- Handle conflicts with original data

**Core Methods**:
- `validate_uploaded_document(user_interaction_state)`: Secondary validation
- `_extract_metadata_from_uploaded_document()`: Document processing
- `_map_entities_to_missing_fields()`: Targeted field mapping

**Technologies Used**:
- Reuses ValidationAgent logic
- LLM semantic mapping
- NER entity extraction
- Confidence scoring

---

### 6. **DataConsolidationAgent** (`data_consolidation_agent.py`)
**Purpose**: Merge original and secondary validation results into final output

**Key Responsibilities**:
- Merge found fields from both validations
- Resolve conflicts using confidence scores
- Generate comprehensive final_input.json
- Calculate completion statistics
- Provide detailed source tracking

**Core Methods**:
- `consolidate_data(original_state, secondary_state)`: Main consolidation
- `_merge_fields()`: Conflict resolution
- `_generate_final_input_json()`: Final output generation

**Conflict Resolution Strategy**:
- Prefer higher confidence scores
- Original data preferred if confidence equal
- Detailed reasoning for each field
- Source tracking (original vs secondary)

**Output**: `final_input.json` with comprehensive field data

---

## 🔄 Workflow Integration

### Complete Multi-Agent Workflow
```
1. User Prompt → ExtractionAgent
   ↓
2. Document Upload → ExtractionAgent
   ↓
3. Metadata Extraction → ValidationAgent
   ↓
4. Field Mapping → QuestionFilterAgent
   ↓
5. User Response → UserInteractionAgent
   ↓
6. Secondary Upload → SecondaryValidationAgent
   ↓
7. Secondary Processing → DataConsolidationAgent
   ↓
8. Final Output → final_input.json
```

### Data Flow Between Agents
```
ExtractionAgent → ValidationAgent
    ↓
ValidationAgent → QuestionFilterAgent
    ↓
QuestionFilterAgent → UserInteractionAgent
    ↓
UserInteractionAgent → SecondaryValidationAgent
    ↓
SecondaryValidationAgent → DataConsolidationAgent
```

## 🎯 Key Features

### Semantic Awareness
- LLM-based semantic mapping
- Context-aware field identification
- Reasoning for each field mapping

### Named Entity Recognition (NER)
- spaCy integration for entity extraction
- Support for multiple entity types
- Enhanced field mapping accuracy

### Confidence Scoring
- 0.0-1.0 confidence scores for all fields
- Used in conflict resolution
- Quality assessment for extracted data

### Error Handling
- Graceful failure handling
- Comprehensive logging
- State persistence across agents

### Session Management
- In-memory session storage
- State tracking across API calls
- Session-specific file generation

## 📊 Performance Metrics

### Typical Results
- **Completion Rate**: 20-30% from initial documents
- **Field Accuracy**: 90%+ for found fields
- **Processing Time**: 30-60 seconds per document
- **Supported Formats**: PDF, DOCX, TXT

### Scalability
- Modular agent architecture
- Independent agent processing
- Parallel processing capabilities
- Memory-efficient state management

## 🔧 Configuration

### Agent Configuration
Each agent can be configured independently:
- LLM model selection
- Confidence thresholds
- Field mapping rules
- Processing parameters

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API access
- `LOG_LEVEL`: Logging configuration
- `MAX_FILE_SIZE`: File upload limits

## 🚀 Usage Examples

### Basic Workflow
```python
# Initialize agents
extraction_agent = ExtractionAgent()
validation_agent = ValidationAgent()
question_filter_agent = QuestionFilterAgent()
user_interaction_agent = UserInteractionAgent()
secondary_validation_agent = SecondaryValidationAgent()
data_consolidation_agent = DataConsolidationAgent()

# Run workflow
extraction_state = await extraction_agent.process(extraction_state)
validation_state = await validation_agent.validate_document(metadata, session_id)
# ... continue through all agents
```

### Custom Field Mapping
```python
# Add custom field mappings in ValidationAgent
custom_mappings = {
    "custom_field": ["extracted_field_1", "extracted_field_2"],
    "another_field": ["entity_type_1", "entity_type_2"]
}
```

## 🔍 Monitoring and Debugging

### Logging
Each agent provides detailed logging:
- Processing steps
- Error messages
- Performance metrics
- State transitions

### Debugging Tools
- Agent-specific test scripts
- State inspection utilities
- Performance profiling
- Error tracking

## 📈 Future Enhancements

### Planned Improvements
- Database persistence for sessions
- Real-time progress tracking
- Advanced conflict resolution
- Multi-language support
- Enhanced NER models

### Extensibility
- Plugin architecture for new agents
- Custom field definitions
- Integration with external systems
- API versioning support 