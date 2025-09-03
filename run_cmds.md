# Multi-Agent Legal Document Processing - Run Commands

## 🚀 Backend Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Backend Server
```bash
cd drafting
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at: `http://localhost:8000`

## 📋 API Endpoints

### Core Multi-Agent Workflow APIs

#### 1. **User Prompt Collection**
- **Endpoint**: `POST /api/user-prompt`
- **Purpose**: Creates session and collects user prompt
- **Parameters**: 
  - `user_prompt` (Form): User's extraction request
  - `document_type` (Form, optional): Type of document (default: "Share Purchase Agreement")

#### 2. **Document Upload**
- **Endpoint**: `POST /api/upload-document`
- **Purpose**: Upload multiple documents for processing
- **Parameters**:
  - `files` (Form): Multiple document files (PDF, DOCX, TXT)
  - `session_id` (Form, optional): Session ID

#### 3. **Extraction**
- **Endpoint**: `POST /api/extraction/{session_id}`
- **Purpose**: Extract metadata from uploaded documents using ExtractionAgent
- **Parameters**:
  - `session_id` (Path): Session ID

#### 4. **Validation**
- **Endpoint**: `POST /api/validation/{session_id}`
- **Purpose**: Validate extracted data and map to expected fields using ValidationAgent
- **Parameters**:
  - `session_id` (Path): Session ID

#### 5. **Enhanced Questions**
- **Endpoint**: `POST /api/validation/enhanced-questions/{session_id}`
- **Purpose**: Get filtered questions for missing fields using QuestionFilterAgent
- **Parameters**:
  - `session_id` (Path): Session ID
- **response**
  -`{
  "status": "success",
  "session_id": "ea8ed61e-d7a3-4542-9912-5f9282b460f4",
  "filtered_questions": [
    {
      "field_name": "Seller's Guarantor",
      "question_text": "Who is the seller's guarantor (if any)?",
      "question_type": "text_input",
      "field_description": "Entity guaranteeing seller's obligations",
      "is_required": true,
      "placeholder": "e.g., Parent Company Ltd.",
      "options": null
    },
    {
      "field_name": "Buyer's Guarantor",
      "question_text": "Who is the buyer's guarantor (if any)?",
      "question_type": "text_input",
      "field_description": "Entity guaranteeing buyer's obligations",
      "is_required": true,
      "placeholder": "e.g., Buyer Parent Corp.",
      "options": null
    },
    {
      "field_name": "Target Company",
      "question_text": "What is the target company being acquired?",
      "question_type": "text_input",
      "field_description": "The company whose shares/assets are being sold",
      "is_required": true,
      "placeholder": "e.g., Target Business Ltd.",
      "options": null
    },
    {
      "field_name": "Enterprise Value / Price",
      "question_text": "What is the enterprise value or purchase price?",
      "question_type": "text_input",
      "field_description": "Total consideration for the transaction",
      "is_required": true,
      "placeholder": "e.g., $10,000,000 USD",
      "options": null
    },
    {
      "field_name": "Material Contracts",
      "question_text": "What material contracts are included/excluded?",
      "question_type": "text_input",
      "field_description": "Key contracts that transfer with the business",
      "is_required": true,
      "placeholder": "e.g., Customer contracts, supplier agreements",
      "options": null
    },
    {
      "field_name": "Indemnified Party / Claim",
      "question_text": "Who are the indemnified parties and what claims are covered?",
      "question_type": "text_input",
      "field_description": "Indemnification structure and coverage",
      "is_required": true,
      "placeholder": "e.g., Buyer indemnified for pre-closing tax claims",
      "options": null
    },
    {
      "field_name": "Regulatory Approvals",
      "question_text": "What regulatory approvals are required?",
      "question_type": "text_input",
      "field_description": "Required regulatory consents and approvals",
      "is_required": true,
      "placeholder": "e.g., Competition authority, sector regulator",
      "options": null
    }
  ],
  "total_filtered_questions": 7,
  "total_missing_fields": 26,
  "filtering_criteria": "15 specific LOI fields",
  "next_step": "Get questions using /api/validation/questions/{session_id}"
}`

#### 6. **Secondary Document Upload**
- **Endpoint**: `POST /api/validation/secondary-upload/{session_id}`
- **Purpose**: Upload additional documents for missing fields using UserInteractionAgent
- **Parameters**:
  - `session_id` (Path): Session ID
  - `files` (Form): Additional document files
  - `user_response` (Form): "yes" or "no"

#### 7. **Secondary Validation**
- **Endpoint**: `POST /api/validation/secondary-process/{session_id}`
- **Purpose**: Process secondary documents using SecondaryValidationAgent
- **Parameters**:
  - `session_id` (Path): Session ID

#### 8. **Data Consolidation**
- **Endpoint**: `POST /api/validation/consolidate/{session_id}`
- **Purpose**: Merge original and secondary validation results using DataConsolidationAgent
- **Parameters**:
  - `session_id` (Path): Session ID


#### 9. **prepare-drafting**
- **Endpoint**: `POST /api/prepare-drafting/{session_id}`
- **Purpose**: prepare for drafting
- **Parameters**:
  - `session_id` (Path): Session ID

#### 10. **prepare-drafting**
- **Endpoint**: `POST /api/generate-spa`
- **Purpose**: start drafting
- **Parameters in body**:
  - `sync_session_id` (body): Session ID

#### 11. **Real-time Section Progress API**
- **Endpoint**: `POST /api/spa-sections-progress/{session_id}`
- **Purpose**: Real-time Section Progress API
- **Parameters**:
  - `session_id` (Path): Session ID
- **response**:
  - `{
  "session_id": "ea8ed61e-d7a3-4542-9912-5f9282b460f4",
  "status": "completed",
  "overall_progress": 100,
  "current_step": "Incremental SPA generation completed successfully",
  "sections": {
    "total": 15,
    "completed": 15,
    "completion_percentage": 100,
    "details": [
      {
        "article_number": 1,
        "title": "DEFINITIONS AND INTERPRETATION",
        "filename": "section_01_definitions_and_interpretation.md",
        "completed_at": "2025-07-29T14:52:43.532146",
        "clauses_count": 3,
        "status": "completed"
      },
      {
        "article_number": 2,
        "title": "PURCHASE AND SALE",
        "filename": "section_02_purchase_and_sale.md",
        "completed_at": "2025-07-29T14:53:13.256554",
        "clauses_count": 5,
        "status": "completed"
      },
      {
        "article_number": 3,
        "title": "CONDITIONS PRECEDENT",
        "filename": "section_03_conditions_precedent.md",
        "completed_at": "2025-07-29T14:53:23.289964",
        "clauses_count": 1,
        "status": "completed"
      },
      {
        "article_number": 4,
        "title": "REPRESENTATIONS AND WARRANTIES",
        "filename": "section_04_representations_and_warranties.md",
        "completed_at": "2025-07-29T14:53:56.345868",
        "clauses_count": 5,
        "status": "completed"
      },
      {
        "article_number": 5,
        "title": "CLOSING",
        "filename": "section_05_closing.md",
        "completed_at": "2025-07-29T14:54:51.196582",
        "clauses_count": 7,
        "status": "completed"
      },
      {
        "article_number": 6,
        "title": "WARRANTIES",
        "filename": "section_06_warranties.md",
        "completed_at": "2025-07-29T14:55:30.229746",
        "clauses_count": 5,
        "status": "completed"
      },
      {
        "article_number": 7,
        "title": "GUARANTOR WARRANTIES",
        "filename": "section_07_guarantor_warranties.md",
        "completed_at": "2025-07-29T14:55:42.948202",
        "clauses_count": 2,
        "status": "completed"
      },
      {
        "article_number": 8,
        "title": "BUYER WARRANTIES",
        "filename": "section_08_buyer_warranties.md",
        "completed_at": "2025-07-29T14:56:01.485880",
        "clauses_count": 2,
        "status": "completed"
      },
      {
        "article_number": 9,
        "title": "CARVE OUT",
        "filename": "section_09_carve_out.md",
        "completed_at": "2025-07-29T14:57:32.444508",
        "clauses_count": 14,
        "status": "completed"
      },
      {
        "article_number": 10,
        "title": "UNDERTAKINGS",
        "filename": "section_10_undertakings.md",
        "completed_at": "2025-07-29T14:59:21.671320",
        "clauses_count": 12,
        "status": "completed"
      },
      {
        "article_number": 11,
        "title": "GUARANTEES",
        "filename": "section_11_guarantees.md",
        "completed_at": "2025-07-29T14:59:40.505042",
        "clauses_count": 2,
        "status": "completed"
      },
      {
        "article_number": 12,
        "title": "COMPENSATION",
        "filename": "section_12_compensation.md",
        "completed_at": "2025-07-29T15:01:06.889114",
        "clauses_count": 10,
        "status": "completed"
      },
      {
        "article_number": 13,
        "title": "TAX COVENANT",
        "filename": "section_13_tax_covenant.md",
        "completed_at": "2025-07-29T15:01:14.345926",
        "clauses_count": 1,
        "status": "completed"
      },
      {
        "article_number": 14,
        "title": "PAYMENT",
        "filename": "section_14_payment.md",
        "completed_at": "2025-07-29T15:01:50.814880",
        "clauses_count": 5,
        "status": "completed"
      },
      {
        "article_number": 15,
        "title": "MISCELLANEOUS",
        "filename": "section_15_miscellaneous.md",
        "completed_at": "2025-07-29T15:03:06.669437",
        "clauses_count": 11,
        "status": "completed"
      }
    ]
  },
  "timestamps": {
    "start_time": "2025-07-29T14:52:14.219139",
    "completion_time": "2025-07-29T15:03:06.705340"
  },
  "output_files": {
    "spa_markdown_path": "generated_spas\\ea8ed61e-d7a3-4542-9912-5f9282b460f4\\SPA_ea8ed61e-d7a3-4542-9912-5f9282b460f4.md",
    "spa_text_path": "generated_spas\\ea8ed61e-d7a3-4542-9912-5f9282b460f4\\SPA_ea8ed61e-d7a3-4542-9912-5f9282b460f4.txt",
    "metadata_path": "generated_spas\\ea8ed61e-d7a3-4542-9912-5f9282b460f4\\metadata_ea8ed61e-d7a3-4542-9912-5f9282b460f4.json"
  },
  "incremental_generation": true
}`

#### 12. ** Get SPA Content API**
- **Endpoint**: `POST /api/spa-content/{session_id}`
- **Purpose**: Returns the current content of the SPA markdown file, even if still under construction. Perfect for real-time viewing of generated content as sections are completed.
- **Parameters**:
  - `session_id` (Path): Session ID


## 🔧 Complete Workflow Curl Commands

### Step 1: Create Session with User Prompt
```bash
curl -X POST "http://localhost:8000/api/user-prompt" \
  -F "user_prompt=Extract all legal entities and financial terms from these LOI documents" \
  -F "document_type=Share Purchase Agreement"
```

### Step 2: Upload Documents
```bash
curl -X POST "http://localhost:8000/api/upload-document" \
  -F "files=@docs/1.pdf" \
  -F "files=@docs/2.pdf" \
  -F "files=@docs/3.pdf" \
  -F "session_id=YOUR_SESSION_ID"
```

### Step 3: Run Extraction
```bash
curl -X POST "http://localhost:8000/api/extraction/YOUR_SESSION_ID"
```

### Step 4: Run Validation
```bash
curl -X POST "http://localhost:8000/api/validation/YOUR_SESSION_ID"
```

### Step 5: Get Enhanced Questions
```bash
curl -X POST "http://localhost:8000/api/validation/enhanced-questions/YOUR_SESSION_ID"
```

### Step 6: Secondary Document Upload (User says "yes")
```bash
curl -X POST "http://localhost:8000/api/validation/secondary-upload/YOUR_SESSION_ID" \
  -F "files=@docs/1.pdf" \
  -F "user_response=yes"
```

### Step 7: Process Secondary Validation
```bash
curl -X POST "http://localhost:8000/api/validation/secondary-process/YOUR_SESSION_ID"
```

### Step 8: Consolidate Data
```bash
curl -X POST "http://localhost:8000/api/validation/consolidate/YOUR_SESSION_ID"
```

## 🧪 Automated Testing

### Run Complete Workflow Test
```bash
./test_final_workflow.sh
```

This script automatically:
1. Creates a session
2. Uploads test documents
3. Runs the complete multi-agent workflow
4. Generates final_input.json

## 📊 Expected Output

### Final Results Location
- **Final Input File**: `final_data/final_input_{session_id}_{timestamp}.json`
- **Structured Fields**: `structured_extracted_fields/structured_extracted_fields_{session_id}.json`
- **Missing Fields**: `missing_fields/missing_fields_{session_id}.json`

### Sample Final Input Structure
```json
{
  "document_id": "session_id",
  "consolidation_timestamp": "2025-07-27T05:26:10.409679",
  "completion_rate": 0.23529411764705882,
  "total_fields": 34,
  "found_fields_count": 8,
  "still_missing_count": 26,
  "found_fields": {
    "Seller": {
      "value": "NordGlobe AB",
      "confidence": 0.9,
      "source": "original",
      "reasoning": "Direct mapping from extracted field: Seller",
      "extraction_timestamp": "2025-07-27T05:25:37.782904"
    }
  },
  "still_missing_fields": ["Seller's Guarantor", "Buyer's Guarantor", ...],
  "source_breakdown": {
    "original_source": {...},
    "secondary_source": {...}
  },
  "statistics": {
    "original_found_count": 8,
    "secondary_found_count": 0,
    "total_found_count": 8,
    "completion_percentage": 23.52941176470588,
    "missing_percentage": 76.47058823529412
  }
}
```

## 🔍 Troubleshooting

### Common Issues
1. **Port Already in Use**: Kill existing process with `lsof -i :8000` and `kill -9 PID`
2. **Missing Dependencies**: Run `pip install -r requirements.txt`
3. **Session Not Found**: Create new session and restart workflow
4. **File Upload Errors**: Check file paths and permissions

### Logs
- Check server logs for detailed error messages
- All agent operations are logged with timestamps
- Session state is maintained in memory (lost on server restart)

## 📁 File Structure
```
drafting/
├── main.py                          # FastAPI application
├── agents/                          # Multi-agent system
│   ├── extraction_agent.py
│   ├── validation_agent.py
│   ├── question_filter_agent.py
│   ├── user_interaction_agent.py
│   ├── secondary_validation_agent.py
│   └── data_consolidation_agent.py
├── services/                        # Core services
├── final_data/                      # Final output files
├── extracted_docs/                  # Extraction results
├── structured_extracted_fields/     # Structured field data
├── missing_fields/                  # Missing field data
├── uploads/                         # Uploaded documents
└── test_final_workflow.sh          # Automated test script
``` 