# 🚀 Running & Testing Commands Guide

## 📋 **Overview**

This guide provides all the commands needed to run the server and test the new synchronous flow API endpoints. You can use either curl commands or Swagger UI for testing.

## 🔧 **Server Setup**

### 1. Configure LLM Service (AWS Bedrock Primary, OpenAI Fallback)

The system is configured to use AWS Bedrock as the primary LLM service with OpenAI as fallback. 

**Option A: Use AWS Bedrock (Recommended - Cost Effective)**
```bash
# Set AWS credentials
export AWS_ACCESS_KEY_ID="your_aws_access_key"
export AWS_SECRET_ACCESS_KEY="your_aws_secret_key"
export AWS_DEFAULT_REGION="us-east-1"
export USE_BEDROCK="true"
```

**Option B: Use OpenAI Only (Fallback)**
```bash
# Set OpenAI API key
export OPENAI_API_KEY="your_openai_api_key"
export USE_BEDROCK="false"
```

### 2. Start Virtual Environment & Server

```bash
# Navigate to drafting directory
cd drafting

# Activate virtual environment
source venv/bin/activate

# Start the server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Verify Server is Running

```bash
# Health check
curl http://localhost:8000/

# Expected response:
# {"message": "Legal Drafting Backend is running"}
```

### 4. Access Swagger UI

Open your browser and navigate to:
```
http://localhost:8000/docs
```

## 🔄 **Complete Synchronous Flow Testing**

### **Step 1: Collect User Prompt**

```bash
curl -X POST "http://localhost:8000/api/user-prompt" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "user_prompt=Generate a comprehensive Share Purchase Agreement with focus on indemnity clauses&document_type=Share Purchase Agreement"
```
f7dc9244-1a6e-4afb-88eb-1b503fc018c7
**Expected Response:**
```json
{
  "status": "success",
  "session_id": "uuid-here",
  "message": "User prompt collected successfully",
  "user_prompt": "Generate a comprehensive Share Purchase Agreement with focus on indemnity clauses",
  "document_type": "Share Purchase Agreement",
  "next_step": "Upload documents using /api/upload-document"
}
```

**Save the `session_id` for next steps!**

### **Step 2: Upload Documents (Multi-file)**

```bash
# Replace SESSION_ID with the actual session_id from Step 1
curl -X POST "http://localhost:8000/api/upload-document" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@uploads/" \
  -F "files=@uploads/" \
  -F "session_id=SESSION_ID"
```
curl -X POST "http://localhost:8000/api/upload-document" -H "Content-Type: multipart/form-data" -F "files=@uploads/LL.pdf" -F "session_id=3cf0aa93-33cb-40a7-a946-df43adaf3b9b"

f7dc9244-1a6e-4afb-88eb-1b503fc018c7
**Expected Response:**
```json
{
  "status": "success",
  "session_id": "SESSION_ID",
  "message": "Successfully uploaded 2 documents",
  "uploaded_files": [
    {
      "file_id": "file-uuid-1",
      "filename": "document1.pdf",
      "size": 123456,
      "preview": "Document preview text..."
    }
  ],
  "next_step": "Run extraction using /api/extraction/{session_id}"
}
```

### **Step 3: Run Extraction**

```bash
# Replace SESSION_ID with your actual session_id
curl -X POST "http://localhost:8000/api/extraction/be50038b-a9c6-454f-a6e2-489719e87250"
```

**Expected Response:**
```json
{
  "status": "success",
  "session_id": "SESSION_ID",
  "message": "Extraction completed successfully",
  "extracted_documents_count": 2,
  "extraction_file": "extracted_docs_SESSION_ID.json",
  "next_step": "Run validation using /api/validation/{session_id}"
}
```

### **Step 4: Run Validation**

```bash
# Replace SESSION_ID with your actual session_id
curl -X POST "http://localhost:8000/api/validation/1556cda0-ee3f-40c6-8fee-ab4bc653e9fe"
```

**Expected Response:**
```json
{
  "status": "success",
  "session_id": "SESSION_ID",
  "message": "Validation completed successfully",
  "found_fields_count": 15,
  "missing_fields_count": 109,
  "missing_fields": ["buyer_guarantor_name", "seller_guarantor_name", ...],
  "found_fields": {"buyer_name": "Entity A", "seller_name": "Entity B", ...},
  "next_step": "Get questions using /api/validation/questions/{session_id}"
}
```

### **Step 5a: Get Next Question**

```bash
# Replace SESSION_ID with your actual session_id
curl -X GET "http://localhost:8000/api/validation/questions/SESSION_ID"
```

**Expected Response:**
```json
{
  "status": "question_available",
  "session_id": "SESSION_ID",
  "field_id": "buyer_guarantor_name",
  "question": "What is the name of the buyer's guarantor?",
  "description": "Please provide the full legal name of the entity or person guaranteeing the buyer's obligations.",
  "field_type": "text",
  "required": true,
  "remaining_questions": 5,
  "total_missing_fields": 109,
  "progress": 72
}
```

### **Step 5b: Submit Answer**

```bash
# Replace SESSION_ID with your actual session_id
curl -X POST "http://localhost:8000/api/validation/answer/SESSION_ID" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "field_id=buyer_guarantor_name&field_value=ABC Guarantor Corp"
```

**Expected Response:**
```json
{
  "status": "success",
  "session_id": "SESSION_ID",
  "message": "Answer for 'buyer_guarantor_name' submitted successfully",
  "field_id": "buyer_guarantor_name",
  "field_value": "ABC Guarantor Corp",
  "remaining_priority_questions": 4,
  "total_answered_fields": 16,
  "next_step": "Get next question using /api/validation/questions/{session_id}"
}
```

**Repeat Steps 5a & 5b until all questions are answered**

### **Step 6: Prepare Final Data**

```bash
# Replace SESSION_ID with your actual session_id
curl -X POST "http://localhost:8000/api/prepare-drafting/SESSION_ID"
```

**Expected Response:**
```json
{
  "status": "success",
  "session_id": "SESSION_ID",
  "message": "Final data prepared successfully",
  "final_file": "final_drafting_input_SESSION_ID.json",
  "structured_fields_count": 20,
  "answered_questions_count": 5,
  "next_step": "Start SPA generation using /api/generate-spa"
}
```

### **Step 7: Generate SPA**

```bash
# Replace SESSION_ID with your actual session_id
curl -X POST "http://localhost:8000/api/generate-spa" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "sync_session_id=SESSION_ID"
```

**Expected Response:**
```json
{
  "status": "started",
  "session_id": "SPA_SESSION_ID",
  "message": "SPA generation started",
  "estimated_time": "3-5 minutes",
  "flow_type": "synchronous"
}
```

**Save the new `session_id` (SPA_SESSION_ID) for monitoring!**

### **Step 8: Monitor Progress**

```bash
# Replace SPA_SESSION_ID with the session_id from Step 7
curl -X GET "http://localhost:8000/api/spa-status/SPA_SESSION_ID"
```

**Expected Response:**
```json
{
  "session_id": "SPA_SESSION_ID",
  "overall_status": "generating",
  "progress": {
    "percentage": 45,
    "current_section": "Section 3: Purchase Price and Adjustments",
    "sections_completed": 2,
    "total_sections": 14
  },
  "sections_status": [...],
  "last_updated": "2025-01-18T10:30:00Z"
}
```

### **Step 9: View Generated Sections**

```bash
# Replace SPA_SESSION_ID with the session_id from Step 7
curl -X GET "http://localhost:8000/api/spa-sections/SPA_SESSION_ID"
```

**Expected Response:**
```json
{
  "session_id": "SPA_SESSION_ID",
  "sections": [
    {
      "section_number": "1",
      "section_title": "DEFINITIONS",
      "content": "Full section content here...",
      "word_count": 1250,
      "status": "completed"
    }
  ],
  "total_sections": 14,
  "completed_sections": 3,
  "total_word_count": 15000,
  "last_updated": "2025-01-18T10:30:00Z"
}
```

### **Step 10: Download Final SPA**

```bash
# Replace SPA_SESSION_ID with the session_id from Step 7
curl -X GET "http://localhost:8000/api/spa/SPA_SESSION_ID" -o "generated_spa.md"
```

## 🔄 **Legacy Flow Testing (Backward Compatibility)**

### **Legacy Upload & Generate**

```bash
# Upload single document (legacy)
curl -X POST "http://localhost:8000/api/upload-document" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@uploads/04952d73-9b0a-457a-b664-47d104caf710.pdf"

# Generate SPA (legacy) - use file_id from upload response
curl -X POST "http://localhost:8000/api/generate-spa" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "file_id=FILE_ID_FROM_UPLOAD&user_prompt=Generate SPA"
```

## 🧪 **Testing with Swagger UI**

1. Open: `http://localhost:8000/docs`
2. Navigate to each endpoint in order
3. Click "Try it out" button
4. Fill in the required parameters
5. Click "Execute"
6. Copy session_ids from responses for next steps

## 🔍 **Troubleshooting**

### **Common Issues:**

1. **Server not starting:**
   ```bash
   # Check if port 8000 is in use
   lsof -i :8000
   
   # Kill existing process if needed
   kill -9 PID
   ```

2. **Import errors:**
   ```bash
   # Check if all dependencies are installed
   pip install -r requirements.txt
   ```

3. **Session not found:**
   - Make sure to use the correct session_id from previous steps
   - Sessions are stored in memory and reset when server restarts

4. **File upload issues:**
   - Ensure the file path is correct
   - Check file permissions
   - Verify file exists in uploads directory

### **Debug Commands:**

```bash
# Check server logs
tail -f server.log

# Test specific endpoint
curl -v http://localhost:8000/api/user-prompt

# Check Python imports
python -c "import main; print('Success')"
```

## 📊 **Expected Flow Timing**

- **Step 1-2**: Instant (< 1 second)
- **Step 3**: 30-60 seconds (extraction)
- **Step 4**: 10-30 seconds (validation)
- **Step 5**: User-dependent (Q&A)
- **Step 6**: 5-10 seconds (preparation)
- **Step 7-9**: 3-5 minutes (SPA generation)

## 🎯 **Success Indicators**

- ✅ All curl commands return 200 status
- ✅ Each step provides clear next_step instructions
- ✅ Progress tracking shows incremental updates
- ✅ Final SPA file is generated successfully
- ✅ Generated SPA contains actual content (not placeholders)

## 📝 **Notes**

- Replace `SESSION_ID` and `SPA_SESSION_ID` with actual values from responses
- Save session IDs between steps for proper flow continuation
- Monitor progress regularly during SPA generation
- Use Swagger UI for easier testing and parameter validation 