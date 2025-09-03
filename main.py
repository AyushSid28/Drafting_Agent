from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse, JSONResponse, Response
import asyncio
import json
import os
import tempfile
import threading
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import logging
import re
import io
from fastapi.responses import Response
import jinja2
from jinja2 import meta, Environment, FileSystemLoader
from agents.extraction_agent import ExtractionAgent, ExtractionState
from graph_builder import run_spa_orchestration


from dynamic_markdown_spa_generator import DynamicMarkdownSPAGenerator
from pathlib import Path

# Add imports for the new models
from models import (
    SPAGenerationStatusResponse, SPASectionResponse, SectionStatus, ClauseStatus, 
    GenerationStatus, SPAProgress, SectionStatusInfo, SectionContent, ClauseContent
)
from dynamic_missing_field_detector import DynamicMissingFieldDetector
from loi_completeness_analyzer import LOICompletenessAnalyzer
from redis_service import RedisService

# Initialize the dynamic field detector
dynamic_field_detector = DynamicMissingFieldDetector()

# Initialize Redis service
redis_service = RedisService()

# Define PROMPT_FIELDS globally
# PROMPT_FIELDS = [
#     "buyer_guarantor_name",
#     "buyer_guarantor_signatory_name",
#     "seller_guarantor_name",
#     "seller_guarantor_signatory_name",
#     "arbitration_organization"
# ]

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Legal Drafting Backend", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis service handles all session and document storage
# Global variables replaced with Redis service methods:
# - spa_generation_sessions -> redis_service.set_spa_session/get_spa_session/delete_spa_session
# - sync_flow_sessions -> redis_service.set_sync_flow_session/get_sync_flow_session/delete_sync_flow_session  
# - uploaded_documents -> redis_service.set_uploaded_document/get_uploaded_document/delete_uploaded_document


# Legacy constant for backward compatibility

@app.get("/")
async def root():
    return {"message": "Legal Drafting Backend is running"}

# Document processing
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    import openai
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.style import WD_STYLE_TYPE
    from docx.oxml.shared import OxmlElement, qn
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

# Initialize OpenAI client
if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
else:
    openai_client = None

# Enhanced LOI Content Analyzer with Smart Text Processing
def extract_relevant_loi_sections(text: str) -> str:
    """Extract the most relevant sections from LOI text for analysis"""
    
    # Split text into lines and look for key sections
    lines = text.split('\n')
    relevant_lines = []
    
    # Keywords that indicate important sections
    key_sections = [
        'party', 'parties', 'buyer', 'seller', 'purchaser', 'vendor',
        'purchase price', 'price', 'consideration', 'amount', 'valuation',
        'shares', 'equity', 'stock', 'percentage', 'ownership',
        'business', 'company', 'corporation', 'entity', 'description',
        'jurisdiction', 'governing law', 'delaware', 'california', 'new york',
        'closing', 'execution', 'effective date', 'completion',
        'transaction', 'acquisition', 'purchase', 'sale', 'merger',
        'due diligence', 'exclusivity', 'no-shop', 'termination',
        'representations', 'warranties', 'conditions', 'agreement'
    ]
    
    # Extract lines containing key information
    for line in lines:
        line_lower = line.lower().strip()
        if any(keyword in line_lower for keyword in key_sections):
            relevant_lines.append(line.strip())
    
    # If we extracted too few lines, add some context
    if len(relevant_lines) < 10:
        # Take first 20 lines as context
        relevant_lines.extend([line.strip() for line in lines[:20] if line.strip()])
    
    # Join and limit to reasonable size (approximately 6000 characters to leave room for prompt)
    relevant_text = '\n'.join(relevant_lines)
    if len(relevant_text) > 6000:
        relevant_text = relevant_text[:6000] + "..."
    
    return relevant_text

async def analyze_loi_content(extracted_text: str) -> Dict[str, Any]:
    """Analyze LOI content to extract key information for Share Purchase Agreement"""
    
    default_response = {
        "party_a": None,
        "party_b": None, 
        "purchase_price": None,
        "shares_info": None,
        "jurisdiction": None,
        "effective_date": None,
        "business_description": None,
        "key_terms": {},
        "transaction_structure": None
    }
    
    if not openai_client or not extracted_text.strip():
        logger.warning("OpenAI client not available or empty text")
        return default_response
    
    try:
        # Extract only relevant sections to fit within token limits
        relevant_text = extract_relevant_loi_sections(extracted_text)
        logger.info(f"Reduced text from {len(extracted_text)} to {len(relevant_text)} characters for analysis")
        
        # Create a more concise prompt that asks for actual values, not field descriptions
        analysis_prompt = f"""Extract the ACTUAL company names and transaction details from this LOI document. 

LOI TEXT:
{relevant_text}

Return JSON with actual values found in the document (use null if not found):
{{
    "party_a": "ACTUAL buyer/purchaser company name from document",
    "party_b": "ACTUAL seller/target company name from document", 
    "purchase_price": "ACTUAL dollar amount or valuation mentioned",
    "shares_info": "ACTUAL percentage or number of shares",
    "jurisdiction": "ACTUAL state/jurisdiction mentioned",
    "effective_date": "ACTUAL date mentioned",
    "business_description": "ACTUAL business description from document",
    "transaction_structure": "ACTUAL transaction type mentioned",
    "key_terms": {{
        "due_diligence_period": "ACTUAL timeline if mentioned",
        "exclusivity_period": "ACTUAL exclusivity period if mentioned"
    }}
}}

IMPORTANT: 
- Extract the REAL company names, not generic descriptions
- Extract REAL numbers and percentages, not placeholders
- Look for specific dollar amounts, dates, and percentages
- If you see "Qlaws", "Atom Arena", or other company names, use those exactly
- Return valid JSON only with actual extracted values"""

        # Use gpt-3.5-turbo for better token efficiency, or gpt-4 with shorter context
        model = "gpt-3.5-turbo"  # More token efficient
        
        # Use LLM service (AWS Bedrock first, OpenAI fallback) to analyze the content
        from services.llm_service import LLMService
        llm_service = LLMService()
        
        response = await llm_service.extract_document_information(relevant_text, "LOI")
        
        # Parse the response from LLM service
        if "error" in response:
            logger.error(f"LLM service error: {response['error']}")
            raise Exception(f"LLM analysis failed: {response['error']}")
        
        analysis_text = response.get("content", "").strip()
        
        # Clean up response (remove any markdown formatting)
        if analysis_text.startswith("```json"):
            analysis_text = analysis_text[7:]
        if analysis_text.endswith("```"):
            analysis_text = analysis_text[:-3]
        analysis_text = analysis_text.strip()
        
        try:
            analysis_result = json.loads(analysis_text)
            logger.info(f"Successfully analyzed LOI: extracted {len(analysis_result)} fields")
            
            # Log extracted information for debugging
            if analysis_result.get('party_a') or analysis_result.get('party_b'):
                logger.info(f"Extracted parties - A: {analysis_result.get('party_a')}, B: {analysis_result.get('party_b')}")
            if analysis_result.get('purchase_price'):
                logger.info(f"Extracted purchase price: {analysis_result.get('purchase_price')}")
                
            return analysis_result
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse OpenAI response as JSON: {e}")
            logger.debug(f"Raw response: {analysis_text}")
            
            # Try to extract basic information manually as fallback
            return extract_manual_fallback(relevant_text)
            
    except Exception as e:
        logger.error(f"Error analyzing LOI content: {str(e)}")
        
        # Try manual extraction as fallback
        try:
            return extract_manual_fallback(extracted_text[:5000])  # Use first 5000 chars
        except Exception as fallback_error:
            logger.error(f"Manual fallback also failed: {fallback_error}")
            return {"error": str(e)}

def extract_manual_fallback(text: str) -> Dict[str, Any]:
    """Manual extraction fallback when OpenAI fails"""
    
    result = {
        "party_a": None,
        "party_b": None, 
        "purchase_price": None,
        "shares_info": None,
        "jurisdiction": None,
        "effective_date": None,
        "business_description": None,
        "key_terms": {},
        "transaction_structure": "stock purchase"  # Default assumption
    }
    
    text_lower = text.lower()
    
    # Try to extract basic information using patterns
    import re
    
    # Look for company names (basic pattern)
    company_patterns = [
        r'([A-Z][a-zA-Z\s&]+(?:LLC|Inc\.?|Corp\.?|Corporation|Company|Co\.?))',
        r'((?:[A-Z][a-z]+\s){1,3}(?:LLC|Inc\.?|Corp\.?|Corporation|Company))'
    ]
    
    companies = []
    for pattern in company_patterns:
        matches = re.findall(pattern, text)
        companies.extend([match.strip() for match in matches if len(match.strip()) > 5])
    
    # Take first two unique companies as parties
    unique_companies = list(dict.fromkeys(companies))  # Remove duplicates while preserving order
    if len(unique_companies) >= 2:
        result["party_a"] = unique_companies[0]
        result["party_b"] = unique_companies[1]
    elif len(unique_companies) == 1:
        result["party_b"] = unique_companies[0]  # Assume single company is the target
    
    # Look for purchase price with enhanced currency detection
    price_patterns = [
        r'\$\s*([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion|thousand)?',
        r'€\s*([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion|thousand)?',
        r'£\s*([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion|thousand)?',
        r'(?:price|consideration|amount|valuation).*?\$\s*([0-9,]+(?:\.[0-9]{2})?)',
        r'(?:price|consideration|amount|valuation).*?€\s*([0-9,]+(?:\.[0-9]{2})?)',
        r'(?:price|consideration|amount|valuation).*?£\s*([0-9,]+(?:\.[0-9]{2})?)',
        r'([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion)\s*(?:dollars?|euros?|pounds?)',
        r'([0-9,]+(?:\.[0-9]{2})?)\s*(?:USD|EUR|GBP)',
        r'([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion)\s*(?:USD|EUR|GBP)',
        # Enhanced patterns for currency detection
        r'(?:enterprise value|purchase price|consideration).*?([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion)?\s*(?:USD|EUR|GBP|€|\$|£)?',
        r'([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion)?\s*(?:USD|EUR|GBP|€|\$|£)',
        r'(?:USD|EUR|GBP|€|\$|£)\s*([0-9,]+(?:\.[0-9]{2})?)\s*(?:million|billion)?'
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, text_lower)
        if match:
            amount = match.group(1)
            # Determine currency from the pattern
            if '€' in pattern or 'eur' in pattern.lower():
                result["purchase_price"] = f"€{amount}"
            elif '£' in pattern or 'gbp' in pattern.lower():
                result["purchase_price"] = f"£{amount}"
            else:
                result["purchase_price"] = f"${amount}"
            break
    
    # Look for shares/equity percentage
    share_patterns = [
        r'([0-9]+\.?[0-9]*)\s*%\s*(?:of|equity|shares|ownership)',
        r'(?:acquiring|purchasing)\s*([0-9]+\.?[0-9]*)\s*%',
        r'(100)\s*%\s*(?:of|acquisition)'
    ]
    
    for pattern in share_patterns:
        match = re.search(pattern, text_lower)
        if match:
            result["shares_info"] = f"{match.group(1)}% of outstanding shares"
            break
    
    # Look for jurisdiction
    jurisdictions = ['delaware', 'california', 'new york', 'texas', 'florida']
    for jurisdiction in jurisdictions:
        if jurisdiction in text_lower:
            result["jurisdiction"] = jurisdiction.title()
            break
    
    logger.info(f"Manual fallback extraction completed: {[k for k, v in result.items() if v]}")
    return result

# Enhanced PDF text extraction
async def extract_pdf_text(file_path: str) -> str:
    """Extract text from PDF file"""
    
    if not PDF_AVAILABLE:
        logger.warning("PyPDF2 not available for PDF extraction")
        return ""
    
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                    
        # Clean the text
        cleaned_text = text.replace('\x00', '').replace('\r\n', '\n').replace('\r', '\n')
        cleaned_text = cleaned_text.encode('utf-8', errors='ignore').decode('utf-8')
        
        logger.info(f"Extracted {len(cleaned_text)} characters from PDF")
        return cleaned_text
        
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}")
        return ""

@app.post("/api/upload-document")
async def upload_document(
    files: List[UploadFile] = File(...),
    session_id: Optional[str] = Form(None)
):
    """
    Step 2: Upload multiple documents (up to 10) for drafting context
    
    This endpoint supports both the new synchronous flow (with session_id) 
    and the legacy flow (without session_id).
    """
    try:
        # Validate file count (max 10 documents)
        if len(files) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 documents allowed")
        
        uploaded_files = []
        
        for file in files:
            file_id = str(uuid.uuid4())
            file_extension = os.path.splitext(file.filename or "")[1].lower()
            stored_filename = f"{file_id}{file_extension}"
            
            upload_dir = "uploads"
            os.makedirs(upload_dir, exist_ok=True)
            file_path = os.path.join(upload_dir, stored_filename)
            
            # Save file
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            logger.info(f"Saved file: {file.filename} -> {file_path} ({len(content)} bytes)")
            
            # Extract text content based on file type
            extracted_text = ""
            if file_extension == ".pdf":
                extracted_text = await extract_pdf_text(file_path)
            else:
                logger.warning(f"Unsupported file type: {file_extension}")
            
            # Analyze LOI content if text was extracted
            loi_analysis = {}
            if extracted_text:
                loi_analysis = await analyze_loi_content(extracted_text)
                logger.info(f"LOI Analysis completed: {list(loi_analysis.keys())}")
            
            file_info = {
                "file_id": file_id,
                "filename": file.filename or "unknown",
                "file_path": file_path,
                "extracted_text": extracted_text,
                "loi_analysis": loi_analysis,
                "upload_time": datetime.now().isoformat(),
                "file_size": len(content),
                "file_extension": file_extension
            }
            
            # Store document information using Redis
            redis_service.set_uploaded_document(file_id, file_info)
            uploaded_files.append(file_info)
        
        # If session_id is provided, update the synchronous flow session
        if session_id:
            session = redis_service.get_sync_flow_session(session_id)
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            session["uploaded_files"] = uploaded_files
            session["status"] = "documents_uploaded"
            session["current_step"] = f"Uploaded {len(uploaded_files)} documents"
            session["progress"] = 20
            redis_service.set_sync_flow_session(session_id, session)
            
            logger.info(f"✅ Step 2: {len(uploaded_files)} documents uploaded for session {session_id}")
            
            return {
                "status": "success",
                "session_id": session_id,
                "message": f"Successfully uploaded {len(uploaded_files)} documents",
                "uploaded_files": [
                    {
                        "file_id": f["file_id"],
                        "filename": f["filename"],
                        "size": f["file_size"],
                        "preview": f["extracted_text"][:200] + "..." if len(f["extracted_text"]) > 200 else f["extracted_text"]
                    }
                    for f in uploaded_files
                ],
                "next_step": "Run extraction using /api/extraction/{session_id}"
            }
        else:
            # Legacy response format (single file)
            primary_file = uploaded_files[0]
            preview_text = primary_file["extracted_text"][:500] + "..." if len(primary_file["extracted_text"]) > 500 else primary_file["extracted_text"]
            
            return {
                "file_id": primary_file["file_id"],
                "filename": primary_file["filename"],
                "extracted_text": preview_text,
                "text_length": len(primary_file["extracted_text"]),
                "loi_analysis": primary_file["loi_analysis"],
                "status": "success",
                "total_files_uploaded": len(uploaded_files)
            }
        
    except Exception as e:
        logger.error(f"Error uploading documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))



def convert_markdown_to_docx(markdown_content: str, document_data: Dict[str, Any]) -> io.BytesIO:
    """Convert markdown content to a professionally formatted .docx document"""
    
    if not DOCX_AVAILABLE:
        raise HTTPException(status_code=500, detail="DOCX library not available")
    
    # Create a new Document
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)
    
    # Define styles
    styles = doc.styles
    
    # Create custom heading styles if they don't exist
    try:
        title_style = styles['Title']
    except KeyError:
        title_style = styles.add_style('Title', WD_STYLE_TYPE.PARAGRAPH)
        title_style.font.size = Pt(18)
        title_style.font.bold = True
        title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_style.paragraph_format.space_after = Pt(12)
    
    # Split content into lines
    lines = markdown_content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Handle different markdown elements
        if line.startswith('# '):
            # Main heading
            heading_text = line[2:].strip()
            paragraph = doc.add_paragraph(heading_text, style='Title')
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
        elif line.startswith('## '):
            # Secondary heading
            heading_text = line[3:].strip()
            paragraph = doc.add_paragraph(heading_text, style='Heading 1')
            
        elif line.startswith('### '):
            # Third level heading
            heading_text = line[4:].strip()
            paragraph = doc.add_paragraph(heading_text, style='Heading 2')
            
        elif line.startswith('**') and line.endswith('**'):
            # Bold text on its own line
            text = line[2:-2].strip()
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(text)
            run.bold = True
            
        elif line.startswith('---'):
            # Horizontal rule - add a line break
            doc.add_paragraph()
            
        elif line.startswith('* '):
            # Bullet point
            text = line[2:].strip()
            paragraph = doc.add_paragraph(text, style='List Bullet')
            
        elif re.match(r'^\d+\. ', line):
            # Numbered list
            text = re.sub(r'^\d+\. ', '', line).strip()
            paragraph = doc.add_paragraph(text, style='List Number')
            
        elif line.startswith('ARTICLE'):
            # Legal article heading
            paragraph = doc.add_paragraph(line, style='Heading 1')
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
        else:
            # Regular paragraph
            paragraph = doc.add_paragraph()
            
            # Handle inline markdown (bold text)
            text = line
            while '**' in text:
                before, after = text.split('**', 1)
                if before:
                    paragraph.add_run(before)
                
                if '**' in after:
                    bold_text, after = after.split('**', 1)
                    run = paragraph.add_run(bold_text)
                    run.bold = True
                    text = after
                else:
                    paragraph.add_run('**' + after)
                    break
            
            if text and '**' not in text:
                paragraph.add_run(text)
    
    # Save to BytesIO
    doc_io = io.BytesIO()
    doc.save(doc_io)
    doc_io.seek(0)
    
    return doc_io


@app.post("/api/user-prompt")
async def collect_user_prompt(
    user_prompt: str = Form(...),
    document_type: Optional[str] = Form("Share Purchase Agreement")
):
    print(">>> /api/user-prompt endpoint hit")
    """
    Step 1: Collect user prompt and create session
    
    This is the first step in the synchronous flow where user provides
    their requirements and document type preferences.
    """
    try:
        # Create new session
        session_id = str(uuid.uuid4())
        
        # Initialize session data
        session_data = {
            "session_id": session_id,
            "user_prompt": user_prompt,
            "document_type": document_type,
            "status": "prompt_collected",
            "created_at": datetime.now().isoformat(),
            "current_step": "User prompt collected",
            "progress": 10,
            "uploaded_files": [],
            "extracted_data": None,
            "validation_data": None,
            "missing_fields": [],
            "answered_fields": {},
            "final_data": None
        }
        redis_service.set_sync_flow_session(session_id, session_data)
        
        logger.info(f"✅ Step 1: User prompt collected for session {session_id}")
        logger.info(f"Prompt: {user_prompt}")
        logger.info(f"Document type: {document_type}")
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": "User prompt collected successfully",
            "user_prompt": user_prompt,
            "document_type": document_type,
            "next_step": "Upload documents using /api/upload-document"
        }
        
    except Exception as e:
        logger.error(f"❌ Step 1 failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to collect user prompt: {str(e)}")

@app.post("/api/extraction/{session_id}")
async def run_extraction(session_id: str):
    """
    Step 3: Run extraction layer on uploaded documents using multi-agent system
    
    This extracts data from all uploaded documents using the ConsolidatedExtractionAgent
    and prepares them for validation against the template.
    """
    try:
        # Check if session exists
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if documents are uploaded
        if not session.get("uploaded_files"):
            raise HTTPException(status_code=400, detail="No documents uploaded. Please upload documents first.")
        
        # Update session status
        session["status"] = "extracting"
        session["current_step"] = "Extracting data from documents using multi-agent system"
        session["progress"] = 30
        redis_service.set_sync_flow_session(session_id, session)
        
        logger.info(f"✅ Step 3: Starting multi-agent extraction for session {session_id}")
        logger.info(f"Documents to extract: {len(session['uploaded_files'])}")
        
        # Import our multi-agent components
        from agents.extraction_agent import ExtractionAgent, ExtractionState
        
        # Prepare documents for extraction
        documents = []
        for file_info in session["uploaded_files"]:
            # Read file content
            with open(file_info["file_path"], "rb") as f:
                content = f.read()
            
            documents.append({
                "content": content,
                "metadata": {
                    "filename": file_info["filename"],
                    "file_path": file_info["file_path"],
                    "file_size": file_info["file_size"]
                }
            })
        
        # Initialize extraction agent
        extraction_agent = ExtractionAgent()
        
        # Create extraction state
        extraction_state = ExtractionState(
            input_data={
                "session_id": session_id,
                "user_prompt": session["user_prompt"],
                "documents": documents
            }
        )
        
        # Process documents with extraction agent
        result_state = await extraction_agent.process(extraction_state)
        
        # Save extraction results to session-specific files
        extraction_output = {
            "session_id": session_id,
            "user_prompt": session["user_prompt"],
            "extracted_documents": [
                remove_bytes({k: v for k, v in content.model_dump().items() if k != "content"})
                for content in result_state.extracted_contents
            ],
            "extraction_metrics": result_state.extraction_metrics,
            "processing_status": "completed"
        }
        
        # Save to session-specific file
        extraction_file = os.path.join(EXTRACTED_DOCS_DIR, f"extracted_docs_{session_id}.json")
        with open(extraction_file, "w") as f:
            logger.info(f"[LOG] Writing extracted docs to {extraction_file}")
            try:
                json.dump(extraction_output, f, indent=2)
            except TypeError as e:
                logger.error(f"JSON serialization error: {e}")
                # Try to identify the problematic field
                for i, doc in enumerate(extraction_output["extracted_documents"]):
                    try:
                        json.dumps(doc)
                    except TypeError as doc_error:
                        logger.error(f"Error in document {i}: {doc_error}")
                        # Try to identify the specific field
                        for key, value in doc.items():
                            try:
                                json.dumps(value)
                            except TypeError as field_error:
                                logger.error(f"Error in field '{key}': {field_error}")
                                logger.error(f"Field type: {type(value)}")
                                if isinstance(value, dict):
                                    for sub_key, sub_value in value.items():
                                        try:
                                            json.dumps(sub_value)
                                        except TypeError as sub_error:
                                            logger.error(f"Error in sub-field '{key}.{sub_key}': {sub_error}")
                raise
        
        # Update session
        session["extracted_data"] = extraction_output
        session["extraction_state"] = remove_bytes(result_state.dict())
        session["status"] = "extraction_completed"
        session["current_step"] = "Extraction completed"
        session["progress"] = 50
        session["extraction_file"] = extraction_file
        redis_service.set_sync_flow_session(session_id, session)
        
        logger.info(f"✅ Step 3: Extraction completed for session {session_id}")
        logger.info(f"Extracted {len(result_state.extracted_contents)} documents")
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": "Extraction completed successfully",
            "extracted_documents_count": len(result_state.extracted_contents),
            "extraction_metrics": result_state.extraction_metrics,
            "extraction_file": extraction_file,
            "next_step": "Run validation using /api/validation/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"❌ Step 3 failed: {str(e)}")
        session = redis_service.get_sync_flow_session(session_id)
        if session:
            session["status"] = "extraction_failed"
            session["error"] = str(e)
            redis_service.set_sync_flow_session(session_id, session)
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")

@app.post("/api/validation/{session_id}")
async def run_validation(session_id: str):
    """
    Step 4: Run validation using multi-agent system
    
    This validates extracted content against templates using the ValidationAgent
    and identifies missing fields that need user input.
    """
    try:
        # Check if session exists
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if extraction is completed
        if session["status"] != "extraction_completed":
            raise HTTPException(status_code=400, detail="Extraction not completed. Please run extraction first.")
        
        # Update session status
        session["status"] = "validating"
        session["current_step"] = "Validating against template using multi-agent system"
        session["progress"] = 60
        redis_service.set_sync_flow_session(session_id, session)
        
        logger.info(f"✅ Step 4: Starting multi-agent validation for session {session_id}")
        
        # Import our multi-agent components
        from agents.validation_agent import ValidationAgent
        
        # Get extraction data from session
        extraction_state = session.get("extraction_state")
        if not extraction_state:
            raise HTTPException(status_code=400, detail="Extraction data not found. Please run extraction first.")
        
        # Get extracted metadata from the extracted_documents structure
        extracted_contents = extraction_state.get("extracted_contents", [])
        if not extracted_contents:
            raise HTTPException(status_code=400, detail="No extracted content found. Please run extraction first.")
        
        # Pass the extracted documents directly to the validation agent
        # The validation agent expects the data in the extracted_documents format
        combined_metadata = {
            "extracted_documents": extracted_contents
        }
        
        # Initialize validation agent
        validation_agent = ValidationAgent()
        
        # Run validation using our multi-agent system
        validation_result = await validation_agent.validate_document(combined_metadata, session_id)
        
        # Save validation results to session-specific files
        missing_fields_file = os.path.join(MISSING_FIELDS_DIR, f"missing_fields_{session_id}.json")
        structured_fields_file = os.path.join(STRUCTURED_EXTRACTED_FIELDS_DIR, f"structured_extracted_fields_{session_id}.json")
        
        # Convert ValidationResult objects to dictionaries for JSON serialization
        found_fields_dict = []
        for field in validation_result.found_fields:
            found_fields_dict.append({
                "field_name": field.field_name,
                "expected_value": field.expected_value,
                "extracted_value": field.extracted_value,
                "confidence": field.confidence,
                "status": field.status.value,
                "reasoning": field.reasoning,
                "source_section": field.source_section,
                "user_input": field.user_input
            })
        
        missing_fields_dict = []
        for field in validation_result.missing_fields:
            missing_fields_dict.append({
                "field_name": field.field_name,
                "expected_value": field.expected_value,
                "extracted_value": field.extracted_value,
                "confidence": field.confidence,
                "status": field.status.value,
                "reasoning": field.reasoning,
                "source_section": field.source_section,
                "user_input": field.user_input
            })
        
        # Save validation results
        with open(missing_fields_file, "w") as f:
            logger.info(f"[LOG] Writing validation results to {missing_fields_file}")
            json.dump({
                "missing_fields": missing_fields_dict,
                "found_fields": found_fields_dict
            }, f, indent=2)
        
        with open(structured_fields_file, "w") as f:
            logger.info(f"[LOG] Writing structured fields to {structured_fields_file}")
            json.dump(found_fields_dict, f, indent=2)
        
        # Update session with validation state
        session["validation_state"] = remove_bytes(validation_result.dict())
        session["validation_data"] = {
            "found_fields": found_fields_dict,
            "missing_fields": missing_fields_dict
        }
        session["status"] = "validation_completed"
        session["current_step"] = "Validation completed"
        session["progress"] = 70
        session["missing_fields_file"] = missing_fields_file
        session["structured_fields_file"] = structured_fields_file
        session["missing_fields"] = missing_fields_dict
        session["answered_fields"] = found_fields_dict.copy()
        redis_service.set_sync_flow_session(session_id, session)
        
        logger.info(f"✅ Step 4: Validation completed for session {session_id}")
        logger.info(f"Found fields: {len(found_fields_dict)}")
        logger.info(f"Missing fields: {len(missing_fields_dict)}")
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": "Validation completed successfully",
            "found_fields_count": len(found_fields_dict),
            "missing_fields_count": len(missing_fields_dict),
            "missing_fields": missing_fields_dict,
            "found_fields": found_fields_dict,
            "next_step": "Get enhanced questions using /api/validation/enhanced-questions/{session_id}" if missing_fields_dict else "Proceed to prepare drafting"
        }
        
    except Exception as e:
        logger.error(f"❌ Step 4 failed: {str(e)}")
        session = redis_service.get_sync_flow_session(session_id)
        if session:
            session["status"] = "validation_failed"
            session["error"] = str(e)
            redis_service.set_sync_flow_session(session_id, session)
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")

@app.get("/api/validation/questions/{session_id}")
async def get_next_question(session_id: str):
    """
    Step 5a: Get next missing field question
    
    Returns the next question for missing fields that need user input.
    Uses dynamic field detection based on LOI analysis instead of hardcoded fields.
    """
    try:
        # Check if session exists
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if validation is completed
        if session["status"] not in ["validation_completed", "question_answered"]:
            raise HTTPException(status_code=400, detail="Validation not completed. Please run validation first.")
        
        # Get missing fields and answered fields
        missing_fields = session.get("missing_fields", [])
        answered_fields = session.get("answered_fields", {})
        
        # Get dynamic required fields based on LOI completeness analysis
        loi_text = session.get("loi_text", "")
        extracted_fields = session.get("found_fields", {})
        
        # Step 1: Analyze LOI completeness (what LOI covers vs lacks)
        loi_completeness = loi_completeness_analyzer.analyze_loi_completeness(extracted_fields)
        
        # Step 2: Get questions for missing fields based on LOI completeness
        missing_field_questions = loi_completeness_analyzer.get_missing_field_questions(
            loi_completeness.missing_common_fields + loi_completeness.missing_detailed_fields
        )
        
        # Filter for high priority fields that haven't been answered
        priority_missing = [
            field for field in missing_field_questions 
            if field.field_name not in answered_fields and field.priority <= 2
        ]
        
        if not priority_missing:
            return {
                "status": "complete",
                "session_id": session_id,
                "message": "All priority questions have been answered",
                "remaining_questions": 0,
                "next_step": "Proceed to prepare drafting using /api/prepare-drafting/{session_id}",
                "loi_completeness_summary": loi_completeness_analyzer.get_completeness_report(loi_completeness)
            }
        
        # Get the next question (LOI completeness question object)
        next_question_obj = priority_missing[0]
        
        # Use the LOI completeness question data
        question_data = {
            "question": next_question_obj.question,
            "description": next_question_obj.description,
            "field_type": next_question_obj.field_type,
            "required": True
        }
        
        logger.info(f"✅ Step 5a: Returning LOI completeness question for field '{next_question_obj.field_name}' in session {session_id}")
        
        return {
            "status": "question_available",
            "session_id": session_id,
            "field_id": next_question_obj.field_name,
            "question": question_data["question"],
            "description": question_data["description"],
            "field_type": question_data["field_type"],
            "required": question_data["required"],
            "remaining_questions": len(priority_missing),
            "total_missing_fields": len(missing_fields),
            "total_loi_questions": len(missing_field_questions),
            "category": next_question_obj.category,
            "priority": next_question_obj.priority,
            "progress": 70 + (10 * (len(missing_field_questions) - len(priority_missing)) / len(missing_field_questions)) if missing_field_questions else 80,
            "loi_completeness_summary": {
                "completeness_score": loi_completeness.completeness_score,
                "loi_quality": loi_completeness.analysis_summary["loi_quality"],
                "missing_categories": loi_completeness.analysis_summary["categories_missing"]
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Step 5a failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get question: {str(e)}")

@app.post("/api/validation/answer/{session_id}")
async def submit_answer(
    session_id: str,
    field_id: str = Form(...),
    field_value: str = Form(...)
):
    """
    Step 5b: Submit answer for missing field
    
    Accepts the user's answer for a missing field and updates the session data.
    """
    logger.info(f"🔍 Step 5b: Starting submit_answer for session {session_id}")
    logger.info(f"🔍 Field ID: {field_id}")
    logger.info(f"🔍 Field Value: {field_value}")
    # Note: We can't easily list all Redis sessions, so we'll skip this debug info
    
    try:
        # Check if session exists
        logger.info(f"🔍 Checking if session {session_id} exists...")
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            logger.error(f"❌ Session {session_id} not found in Redis")
            raise HTTPException(status_code=404, detail="Session not found")
        logger.info(f"🔍 Session found: {session.get('status', 'unknown')}")
        
        # Validate field_id is in missing fields OR in LOI completeness questions
        missing_fields = session.get("missing_fields", [])
        logger.info(f"🔍 Missing fields: {missing_fields}")
        logger.info(f"🔍 Field ID to validate: {field_id}")
        
        # Check if field is in missing fields (from validation)
        if field_id in missing_fields:
            logger.info(f"🔍 Field '{field_id}' found in missing fields")
        else:
            # Check if field is from LOI completeness questions
            loi_text = session.get("loi_text", "")
            extracted_fields = session.get("found_fields", {})
            
            # Get LOI completeness analysis
            loi_completeness = loi_completeness_analyzer.analyze_loi_completeness(extracted_fields)
            missing_field_questions = loi_completeness_analyzer.get_missing_field_questions(
                loi_completeness.missing_common_fields + loi_completeness.missing_detailed_fields
            )
            
            # Check if field is in LOI completeness questions
            loi_field_names = [q.field_name for q in missing_field_questions]
            logger.info(f"🔍 LOI completeness field names: {loi_field_names}")
            
            if field_id in loi_field_names:
                logger.info(f"🔍 Field '{field_id}' found in LOI completeness questions")
            else:
                logger.error(f"❌ Field '{field_id}' is not in missing fields or LOI completeness questions")
                raise HTTPException(status_code=400, detail=f"Field '{field_id}' is not in missing fields or LOI completeness questions")
        
        # Update answered fields
        answered_fields = session.get("answered_fields", {})
        logger.info(f"🔍 Current answered fields: {answered_fields}")
        answered_fields[field_id] = field_value.strip()
        session["answered_fields"] = answered_fields
        logger.info(f"🔍 Updated answered fields: {answered_fields}")
        
        # Update session status
        session["status"] = "question_answered"
        session["current_step"] = f"Answered: {field_id}"
        redis_service.set_sync_flow_session(session_id, session)
        
        # Update structured fields file
        structured_fields_file = session.get("structured_fields_file", os.path.join(STRUCTURED_EXTRACTED_FIELDS_DIR, f"structured_extracted_fields_{session_id}.json"))
        logger.info(f"🔍 Writing to structured fields file: {structured_fields_file}")
        try:
            with open(structured_fields_file, "w") as f:
                json.dump(answered_fields, f, indent=2)
            logger.info(f"🔍 Successfully wrote to {structured_fields_file}")
        except Exception as file_error:
            logger.error(f"❌ Error writing to file: {file_error}")
            raise
        
        # Check how many questions remain (simplified approach)
        remaining_missing = [
            field for field in missing_fields 
            if field not in answered_fields
        ]
        
        logger.info(f"✅ Step 5b: Answer submitted for field '{field_id}' in session {session_id}")
        logger.info(f"Answer: {field_value}")
        logger.info(f"Remaining questions: {len(remaining_missing)}")
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": f"Answer for '{field_id}' submitted successfully",
            "field_id": field_id,
            "field_value": field_value,
            "remaining_priority_questions": len(remaining_missing),
            "total_answered_fields": len(answered_fields),
            "next_step": "Get next question using /api/validation/questions/{session_id}" if remaining_missing else "Proceed to prepare drafting using /api/prepare-drafting/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"❌ Step 5b failed: {str(e)}")
        logger.error(f"Exception type: {type(e)}")
        logger.error(f"Exception details: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")

@app.post("/api/prepare-drafting/{session_id}")
async def prepare_drafting(session_id: str):
    """
    Step 6: Final data preparation
    
    Combines all collected data into final JSON format for SPA generation.
    """
    try:
        # Check if session exists
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if validation is completed
        if session["status"] not in ["validation_completed", "question_answered"]:
            raise HTTPException(status_code=400, detail="Validation not completed. Please complete validation first.")
        
        # Update session status
        session["status"] = "preparing_drafting"
        session["current_step"] = "Preparing final data for drafting"
        session["progress"] = 85
        
        logger.info(f"✅ Step 6: Preparing final data for session {session_id}")
        
        # Load extracted documents
        extraction_file = session.get("extraction_file", os.path.join(EXTRACTED_DOCS_DIR, f"extracted_docs_{session_id}.json"))
        with open(extraction_file, "r") as f:
            extracted_data = json.load(f)
        
        # Load structured fields (includes answered questions)
        structured_fields_file = session.get("structured_fields_file", os.path.join(STRUCTURED_EXTRACTED_FIELDS_DIR, f"structured_extracted_fields_{session_id}.json"))
        with open(structured_fields_file, "r") as f:
            structured_fields = json.load(f)
        
        # Create final output
        final_data = {
            "user_prompt": session["user_prompt"],
            "extracted_documents": extracted_data.get("extracted_documents", []),
            "final_structured_fields": structured_fields,
            "pipeline_metadata": {
                "session_id": session_id,
                "original_files": [f["filename"] for f in session["uploaded_files"]],
                "document_type": session["document_type"],
                "processing_timestamp": datetime.now().isoformat(),
                "pipeline_version": "2.0_synchronous",
                "total_answered_questions": len(session.get("answered_fields", {})),
                "extraction_method": "synchronous_flow"
            }
        }
        
        # Save final output
        final_file = os.path.join(FINAL_DRAFTING_INPUT_DIR, f"final_drafting_input_{session_id}.json")
        with open(final_file, "w") as f:
            logger.info(f"[LOG] Writing final drafting input to {final_file}")
            json.dump(final_data, f, indent=2)
        
        # Update session
        session["final_data"] = final_data
        session["status"] = "drafting_prepared"
        session["current_step"] = "Ready for SPA generation"
        session["progress"] = 90
        session["final_file"] = final_file
        redis_service.set_sync_flow_session(session_id, session)
        
        logger.info(f"✅ Step 6: Final data prepared for session {session_id}")
        logger.info(f"Final file: {final_file}")
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": "Final data prepared successfully",
            "final_file": final_file,
            "structured_fields_count": len(structured_fields),
            "answered_questions_count": len(session.get("answered_fields", {})),
            "next_step": "Start SPA generation using /api/generate-spa"
        }
        
    except Exception as e:
        logger.error(f"❌ Step 6 failed: {str(e)}")
        session = redis_service.get_sync_flow_session(session_id)
        if session:
            session["status"] = "preparation_failed"
            session["error"] = str(e)
            redis_service.set_sync_flow_session(session_id, session)
        raise HTTPException(status_code=500, detail=f"Failed to prepare drafting data: {str(e)}")

# ========================================
# END OF NEW SYNCHRONOUS FLOW ENDPOINTS
# ========================================

@app.post("/api/upload-loi")
async def upload_loi(file: UploadFile = File(...)):
    """
    Upload LOI PDF for processing through the extraction and validation pipeline
    """
    try:
        logger.info(f"=== UPLOAD LOI ===")
        logger.info(f"File: {file.filename}")
        
        # Step 1: Save uploaded file
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1].lower()
        stored_filename = f"{file_id}{file_extension}"
        
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, stored_filename)
        
        content = await file.read()
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        logger.info(f"✅ File saved to {file_path}")
        
        # Store file info for later use
        file_info = {
            "filename": file.filename,
            "file_path": file_path,
            "upload_time": datetime.now().isoformat(),
            "file_size": len(content),
            "status": "uploaded"
        }
        redis_service.set_uploaded_document(file_id, file_info)
        
        return {
            "status": "success",
            "message": "LOI uploaded successfully",
            "file_id": file_id,
            "filename": file.filename,
            "file_size": len(content)
        }
        
    except Exception as e:
        logger.error(f"❌ LOI upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"LOI upload failed: {str(e)}")

@app.post("/api/generate-spa")
async def generate_spa(
    file_id: Optional[str] = Form(None),
    sync_session_id: Optional[str] = Form(None),
    user_prompt: Optional[str] = Form("Generate a comprehensive Share Purchase Agreement"),
    document_type: Optional[str] = Form("Share Purchase Agreement")
):
    """
    🚀 **SPA Generation API with Incremental Section Saving**
    
    Step 7: Trigger SPA generation process with real-time section completion
    
    **NEW FEATURES:**
    - ✅ Sections are saved incrementally as they're generated
    - ✅ Main SPA file is built by appending completed sections
    - ✅ Real-time progress tracking per section
    - ✅ Individual section files are created immediately upon completion
    
    **Usage:**
    1. Call this endpoint to start generation
    2. Use `/api/spa-sections-progress/{session_id}` for real-time section updates
    3. Use `/api/spa-status/{session_id}` for overall progress
    4. Access completed sections immediately via individual section files
    
    **Benefits:**
    - No need to wait for entire SPA to complete
    - See progress section by section
    - Access completed sections immediately
    - Better user experience with live updates
    
    This endpoint supports both:
    1. New synchronous flow (with sync_session_id from prepare-drafting)
    2. Legacy flow (with file_id from upload-loi)
    """
    try:
        logger.info(f"=== GENERATE SPA ===")
        
        # Determine which flow to use
        if sync_session_id:
            # New synchronous flow
            logger.info(f"Using synchronous flow with session_id: {sync_session_id}")
            
            # Validate sync session exists
            sync_session = redis_service.get_sync_flow_session(sync_session_id)
            if not sync_session:
                raise HTTPException(status_code=404, detail="Synchronous session not found")
            
            # Check if preparation is completed
            if sync_session["status"] != "drafting_prepared":
                raise HTTPException(status_code=400, detail="Drafting preparation not completed. Please run prepare-drafting first.")
            
            # Get data from sync session
            user_prompt = sync_session["user_prompt"]
            document_type = sync_session["document_type"]
            filename = sync_session["uploaded_files"][0]["filename"]
            
            # Create SPA generation session
            spa_session_id = sync_session_id
            
            spa_session_data = {
                "status": "processing",
                "sync_session_id": sync_session_id,
                "filename": filename,
                "user_prompt": user_prompt,
                "document_type": document_type,
                "start_time": datetime.now().isoformat(),
                "current_step": "Starting SPA generation from prepared data",
                "progress": 0,
                "steps_completed": [],
                "error": None,
                "output_files": {},
                "flow_type": "synchronous",
                # Section tracking for incremental generation
                "sections_completed": [],
                "completed_sections": {},
                "total_sections": 0
            }
            
            redis_service.set_spa_session(spa_session_id, spa_session_data)
            
            # Start the generation process using prepared data
            asyncio.create_task(run_spa_generation_from_sync_session(spa_session_id, sync_session_id))
            
            logger.info(f"✅ Step 7: SPA generation started for sync session {sync_session_id}")
            
        else:
            # Legacy flow
            logger.info(f"Using legacy flow with file_id: {file_id}")
            
            if not file_id:
                raise HTTPException(status_code=400, detail="Either file_id or sync_session_id is required")
            
            # Validate file exists
            doc_info = redis_service.get_uploaded_document(file_id)
            if not doc_info:
                raise HTTPException(status_code=404, detail="File not found. Please upload LOI first.")
            
            # Create SPA generation session
            spa_session_id = str(uuid.uuid4())
            
            spa_session_data = {
                "status": "processing",
                "file_id": file_id,
                "filename": doc_info["filename"],
                "user_prompt": user_prompt,
                "document_type": document_type,
                "start_time": datetime.now().isoformat(),
                "current_step": "Starting extraction and validation pipeline",
                "progress": 0,
                "steps_completed": [],
                "error": None,
                "output_files": {},
                "flow_type": "legacy",
                # Section tracking for incremental generation
                "sections_completed": [],
                "completed_sections": {},
                "total_sections": 0
            }
            
            redis_service.set_spa_session(spa_session_id, spa_session_data)
            
            # Start the legacy generation process
            asyncio.create_task(run_spa_generation_pipeline(spa_session_id, doc_info["file_path"], user_prompt, document_type))
            
            logger.info(f"✅ SPA generation started for file {file_id}")
        
        return {
            "status": "started",
            "session_id": spa_session_id,
            "message": "SPA generation started in background",
            "estimated_time": "3-5 minutes",
            "flow_type": "synchronous" if sync_session_id else "legacy",
            "note": "Generation is running in background. Use /api/spa-status/{session_id} to check progress."
        }
        
    except Exception as e:
        logger.error(f"❌ SPA generation failed to start: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SPA generation failed to start: {str(e)}")

@app.get("/api/status/{session_id}")
async def get_spa_status(session_id: str):
    """
    Get real-time status of SPA generation process
    """
    try:
        session = redis_service.get_spa_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Add section-by-section progress tracking
        section_progress = {}
        if session["status"] == "generating":
            section_dir = Path("generated_spas") / session_id / "sections"
            if section_dir.exists():
                section_files = list(section_dir.glob("section_*.md"))
                completed_sections = len(section_files)
                section_progress = {
                    "completed_sections": completed_sections,
                    "total_sections": 15,
                    "section_percentage": int((completed_sections / 15) * 100)
                }
        
        return {
            "session_id": session_id,
            "status": session["status"],
            "current_step": session["current_step"],
            "progress": session["progress"],
            "steps_completed": session["steps_completed"],
            "start_time": session["start_time"],
            "error": session.get("error"),
            "output_files": session.get("output_files", {}),
            "estimated_remaining_time": calculate_estimated_time(session),
            "section_progress": section_progress
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")

@app.get("/api/spa/{session_id}")
async def get_spa_document(session_id: str):
    """
    Return the generated SPA as a formatted Word document (.docx)
    """
    try:
        session = redis_service.get_spa_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session["status"] != "completed":
            raise HTTPException(status_code=400, detail=f"SPA generation not completed. Current status: {session['status']}")
        
        if "spa_markdown_path" not in session["output_files"]:
            raise HTTPException(status_code=404, detail="SPA Markdown file not found")
        
        file_path = session["output_files"]["spa_markdown_path"]
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="SPA file no longer exists")
        
        # Read the markdown content
        with open(file_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
        
        # Convert markdown to docx
        document_data = {}  # Empty dict since it's not used in the function
        docx_buffer = convert_markdown_to_docx(markdown_content, document_data)
        
        filename = f"SPA_{session['filename']}_{session_id[:8]}.docx"
        
        return StreamingResponse(
            io.BytesIO(docx_buffer.read()),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get SPA document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get SPA document: {str(e)}")

@app.get("/api/spa-markdown/{session_id}")
async def get_spa_markdown(session_id: str):
    """
    Return the generated SPA Markdown file (legacy endpoint)
    """
    try:
        session = redis_service.get_spa_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session["status"] != "completed":
            raise HTTPException(status_code=400, detail=f"SPA generation not completed. Current status: {session['status']}")
        
        if "spa_markdown_path" not in session["output_files"]:
            raise HTTPException(status_code=404, detail="SPA Markdown file not found")
        
        file_path = session["output_files"]["spa_markdown_path"]
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="SPA file no longer exists")
        
        # Read and return the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        filename = f"SPA_{session['filename']}_{session_id[:8]}.md"
        
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get SPA markdown: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get SPA markdown: {str(e)}")

@app.post("/api/test/generate-single-section")
async def test_generate_single_section(
    session_id: str = Form(...),
    section_number: int = Form(...)
):
    """
    Test endpoint to generate a single section based on session ID and section number.
    Useful for testing and debugging specific sections.
    
    Args:
        session_id: The session ID containing the required data
        section_number: The article/section number to generate (1-15)
    
    Returns:
        JSON response with the generated section content and metadata
    """
    try:
        logger.info(f"🧪 Test: Generating single section {section_number} for session {session_id}")
        
        # Import the test function from graph_builder
        from graph_builder import generate_single_section_test
        
        # Call the test function
        result = generate_single_section_test(session_id, section_number)
        
        # Log the result
        if result["status"] == "success":
            logger.info(f"✅ Test completed: Generated section {section_number} with {result['clauses_generated']} clauses")
            logger.info(f"📁 Test file saved to: {result['test_file_path']}")
        else:
            logger.error(f"❌ Test failed: {result['error']}")
        
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"❌ Test endpoint failed: {str(e)}")
        error_response = {
            "status": "error",
            "session_id": session_id,
            "section_number": section_number,
            "error": f"Test endpoint error: {str(e)}",
            "generated_at": datetime.now().isoformat()
        }
        return JSONResponse(content=error_response, status_code=500)

async def run_spa_generation_pipeline(session_id: str, file_path: str, user_prompt: str, document_type: str):
    """
    Run the complete SPA generation pipeline in the background
    """
    session = redis_service.get_spa_session(session_id)
    if not session:
        raise Exception(f"Session {session_id} not found")
    
    try:
        # Step 1: Update status and run extraction
        session["status"] = "extracting"
        session["current_step"] = "Extracting data from LOI document"
        session["progress"] = 10
        redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] Starting extraction pipeline")
        
        # Read file content
        with open(file_path, "rb") as f:
            content = f.read()
        
        # Run extraction pipeline
        import uuid as uuid_module
        
        user_id = str(uuid_module.uuid4())
        extraction_session_id = str(uuid_module.uuid4())
        
        documents = [{
            "content": content,
            "metadata": {"filename": os.path.basename(file_path)}
        }]
        
        extraction_state = ExtractionState(
            input_data={
                "user_id": user_id,
                "session_id": extraction_session_id,
                "user_prompt": user_prompt,
                "documents": documents
            }
        )
        
        extraction_agent = ExtractionAgent()
        result_state = await extraction_agent.process(extraction_state)
        
        # Save extraction results
        extraction_output = {
            "user_id": user_id,
            "session_id": extraction_session_id,
            "user_prompt": user_prompt,
            "extracted_documents": [content.model_dump() for content in result_state.extracted_contents]
        }
        
        with open("extracted_docs.json", "w") as f:
            json.dump(extraction_output, f, indent=2)
        
        session["steps_completed"].append("extraction")
        redis_service.set_spa_session(session_id, session)
        logger.info(f"[{session_id}] ✅ Extraction completed")
        
        # Step 2: Validation
        session["status"] = "validating"
        session["current_step"] = "Validating extracted data against SPA template"
        session["progress"] = 30
        redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] Starting validation pipeline")
        
        from validate_extraction_vs_template import async_validate_extraction_vs_template
        await async_validate_extraction_vs_template()
        
        session["steps_completed"].append("validation")
        redis_service.set_spa_session(session_id, session)
        logger.info(f"[{session_id}] ✅ Validation completed")
        
        # Step 3: Final preparation
        session["status"] = "preparing"
        session["current_step"] = "Preparing final input for SPA generation"
        session["progress"] = 50
        redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] Preparing final input")
        
        # Load validated data
        with open("extracted_docs.json", "r") as f:
            extracted_data = json.load(f)
        
        with open("structured_extracted_fields.json", "r") as f:
            structured_fields = json.load(f)
        
        # Create final input for SPA generation
        final_data = {
            "user_prompt": user_prompt,
            "extracted_documents": extracted_data.get("extracted_documents", []),
            "final_structured_fields": structured_fields,
            "pipeline_metadata": {
                "session_id": session_id,
                "original_filename": os.path.basename(file_path),
                "document_type": document_type,
                "processing_timestamp": datetime.now().isoformat(),
                "pipeline_version": "2.0"
            }
        }
        
        with open("final_drafting_input.json", "w") as f:
            json.dump(final_data, f, indent=2)
        
        session["steps_completed"].append("preparation")
        redis_service.set_spa_session(session_id, session)
        logger.info(f"[{session_id}] ✅ Preparation completed")
        
        # Step 4: Generate SPA using cleaned data
        session["status"] = "generating"
        session["current_step"] = "Generating comprehensive SPA document"
        session["progress"] = 70
        redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] Starting SPA generation")
        
        # Call the modified SPA generation function with clean data
        spa_result = await generate_spa_from_clean_data(final_data, session_id)
        
        session["steps_completed"].append("generation")
        session["output_files"].update(spa_result["output_files"])
        redis_service.set_spa_session(session_id, session)
        
        # Step 5: Finalization
        session["status"] = "completed"
        session["current_step"] = "SPA generation completed successfully"
        session["progress"] = 100
        session["completion_time"] = datetime.now().isoformat()
        redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] ✅ SPA generation completed successfully")
        logger.info(f"[{session_id}] Output files: {session['output_files']}")
        
    except Exception as e:
        logger.error(f"[{session_id}] ❌ SPA generation failed: {str(e)}")
        session["status"] = "failed"
        session["error"] = str(e)
        session["current_step"] = f"Failed: {str(e)}"
        redis_service.set_spa_session(session_id, session)


def _generate_comprehensive_spa_from_orchestration(orchestration_result, final_data: Dict[str, Any]) -> str:
    """
    Generate comprehensive SPA content from orchestration results with enhanced data population
    Compatible with both old state objects and new section-by-section dictionary results
    """
    try:
        # Extract clean data from final_data
        from services.data_mapping_service import DataMappingService
        data_mapper = DataMappingService()
        structured_fields = data_mapper.extract_clean_data(final_data)
        
        # Check if this is new section-by-section results (dict) or old state object
        if isinstance(orchestration_result, dict):
            # New section-by-section format - SPA is already built in files
            logger.info("Using section-by-section orchestration results - SPA already generated")
            return "SPA content already generated via section-by-section processing"
        else:
            # Old format - build from orchestration state
            spa_content = _build_comprehensive_spa_from_clauses(orchestration_result, structured_fields)
            logger.info(f"Generated comprehensive SPA content from {len(orchestration_result.generated_clauses)} orchestrated clauses")
            return spa_content
        
    except Exception as e:
        logger.error(f"Failed to generate comprehensive SPA from orchestration: {str(e)}")
        
        # Determine fallback based on orchestration_result type
        if isinstance(orchestration_result, dict):
            # New format fallback
            total_clauses = sum(
                section_info.get("clauses_generated", 0) 
                for section_info in orchestration_result.get("section_results", {}).values()
            )
            fallback_content = f"""# STOCK PURCHASE AGREEMENT

**Generated from section-by-section orchestration results**

## Summary
- Total clauses generated: {total_clauses}
- Sections completed: {len(orchestration_result.get("completed_sections", []))}
- Total sections: {orchestration_result.get("total_sections", 16)}
- Processing mode: Section-by-section
- Errors: {len(orchestration_result.get("errors", []))}

## Status
SPA content generated via section-by-section processing and saved to individual files.
"""
        else:
            # Old format fallback
            fallback_content = f"""# STOCK PURCHASE AGREEMENT

**Generated from orchestration results**

## Summary
- Total clauses generated: {len(orchestration_result.generated_clauses)}
- Library articles used: {len(orchestration_result.clause_mapping)}
- Errors: {len(orchestration_result.errors)}

## Generated Clauses
"""
            for clause_key, clause_content in orchestration_result.generated_clauses.items():
                fallback_content += f"\n### {clause_key}\n{clause_content}\n"
        
        return fallback_content

def _build_comprehensive_spa_from_clauses(orchestration_result, structured_fields: Dict[str, Any]) -> str:
    """
    Build comprehensive SPA from orchestrated clauses with proper structure
    """
    try:
        # Extract party information
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        target_company = structured_fields.get("target_company_name", "[TARGET]")
        purchase_price = structured_fields.get("purchase_price", structured_fields.get("payment_structure", "[PURCHASE_PRICE]"))
        closing_date = structured_fields.get("closing_date", "[CLOSING_DATE]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        
        # Start building comprehensive SPA
        spa_content = f"""# STOCK PURCHASE AGREEMENT

**Date:** July 28, 2025

**Parties:** {buyer_name} (the "Buyer") and {seller_name} (the "Seller")

**Purchase Price:** {purchase_price}

---

"""
        
        # Check format and organize clauses by article
        if isinstance(orchestration_result, dict):
            # New section-by-section format - no individual clauses to process
            return spa_content + "\n**Content generated via section-by-section processing - see individual section files**\n"
        
        # Old format - organize clauses by article
        article_clauses = {}
        for clause_key, clause_content in orchestration_result.generated_clauses.items():
            # Extract article number from clause key (e.g., "get_article_1_clause_1_1_prompt" -> 1)
            if "get_article_" in clause_key:
                parts = clause_key.split("_")
                if len(parts) >= 3:
                    try:
                        article_num = int(parts[2])
                        if article_num not in article_clauses:
                            article_clauses[article_num] = []
                        article_clauses[article_num].append((clause_key, clause_content))
                    except ValueError:
                        continue
        
        # Build each article with its clauses
        for article_num in sorted(article_clauses.keys()):
            article_title = _get_article_title(article_num)
            spa_content += f"## ARTICLE {article_num} - {article_title}\n\n"
            
            # Add note about clause library integration
            spa_content += f"*Note: This section incorporates best practices from {len(orchestration_result.clause_mapping)} clause library articles.*\n\n"
            
            # Add clauses for this article
            for clause_key, clause_content in article_clauses[article_num]:
                # Clean up the clause content
                cleaned_content = _clean_clause_content(clause_content, structured_fields)
                spa_content += f"{cleaned_content}\n\n"
            
            spa_content += "---\n\n"
        
        # Add signatures section
        spa_content += _generate_signatures_section(structured_fields)
        
        return spa_content
        
    except Exception as e:
        logger.error(f"Failed to build comprehensive SPA from clauses: {str(e)}")
        return f"# STOCK PURCHASE AGREEMENT\n\nError building comprehensive SPA: {str(e)}"

def _get_article_title(article_num: int) -> str:
    """Get the title for a given article number"""
    article_titles = {
        1: "DEFINITIONS AND INTERPRETATION",
        2: "PURCHASE AND SALE",
        3: "CONDITIONS PRECEDENT",
        4: "REPRESENTATIONS AND WARRANTIES",
        5: "CLOSING",
        6: "WARRANTIES",
        7: "GUARANTOR WARRANTIES",
        8: "BUYER WARRANTIES",
        9: "CARVE OUT",
        10: "UNDERTAKINGS",
        11: "GUARANTEES",
        12: "COMPENSATION",
        13: "TAX COVENANT",
        14: "PAYMENT",
        15: "MISCELLANEOUS"
    }
    return article_titles.get(article_num, f"ARTICLE {article_num}")

def _clean_clause_content(clause_content: str, structured_fields: Dict[str, Any]) -> str:
    """Clean and format clause content with proper data population"""
    try:
        # Apply forceful placeholder replacement
        from optimized_spa_generator import forceful_party_placeholder_replacement
        
        # Extract key fields for placeholder replacement - handle rich dict values safely
        def safe_extract_string(data, key, default="[UNKNOWN]"):
            value = data.get(key, default)
            if isinstance(value, dict):
                if 'normalized' in value and value['normalized']:
                    return str(value['normalized'])
                elif 'value' in value and value['value']:
                    return str(value['value'])
                else:
                    return str(value)
            return str(value)
        
        buyer_name = safe_extract_string(structured_fields, "buyer_name", "[BUYER]")
        seller_name = safe_extract_string(structured_fields, "seller_name", "[SELLER]")
        target_company = safe_extract_string(structured_fields, "target_company_name", "[TARGET]")
        
        # Apply placeholder replacement
        cleaned_content = forceful_party_placeholder_replacement(
            clause_content, 
            buyer_name, 
            seller_name, 
            target_company, 
            structured_fields
        )
        
        # Remove any markdown formatting that might interfere
        cleaned_content = cleaned_content.replace("**", "").replace("*", "")
        
        return cleaned_content
        
    except Exception as e:
        logger.error(f"Failed to clean clause content: {str(e)}")
        return clause_content

def _generate_signatures_section(structured_fields: Dict[str, Any]) -> str:
    """Generate the signatures section with all parties"""
    buyer_name = structured_fields.get("buyer_name", "[BUYER]")
    seller_name = structured_fields.get("seller_name", "[SELLER]")
    target_company = structured_fields.get("target_company_name", "[TARGET]")
    buyer_guarantor = structured_fields.get("buyer_guarantor", "[BUYER_GUARANTOR]")
    seller_guarantor = structured_fields.get("seller_guarantor", "[SELLER_GUARANTOR]")
    
    return f"""## SIGNATURES

**IN WITNESS WHEREOF**, the parties have executed this Stock Purchase Agreement as of the date first written above.

**BUYER:**
{buyer_name}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER:**
{seller_name}

By: _________________________
Name: _______________________
Title: ______________________

**TARGET COMPANY:**
{target_company}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER'S GUARANTOR:**
{seller_guarantor}

By: _________________________
Name: _______________________
Title: ______________________

**BUYER'S GUARANTOR:**
{buyer_guarantor}

By: _________________________
Name: _______________________
Title: ______________________
"""

async def generate_spa_from_clean_data(final_data: Dict[str, Any], session_id: str) -> Dict[str, Any]:
    """
    Generate SPA using the cleaned and validated data from the pipeline
    Uses the RESTORED comprehensive system with enhanced prompts and section-by-section saving
    """
    try:
        # Import the OPTIMIZED 100-page SPA generation system
        from optimized_spa_generator import OptimizedSPAGenerator
        
        logger.info(f"[{session_id}] Starting optimized 100-page SPA generation using GPT-3.5 Turbo")
        
        # Initialize the optimized generator
        generator = OptimizedSPAGenerator()
        
        # Extract the LOI content from final data
        # Handle both old format (extracted_documents) and new format (found_fields)
        extracted_docs = final_data.get("extracted_documents", [])
        if extracted_docs:
            # Old format - use extracted_documents
            loi_content = extracted_docs[0].get("content", "")
        else:
            # New format - create LOI content from found_fields
            found_fields = final_data.get("found_fields", {})
            if not found_fields:
                raise Exception("No found_fields or extracted_documents found in final data")
            
            # Create a summary LOI content from the found fields
            loi_content_parts = []
            for field_name, field_data in found_fields.items():
                if isinstance(field_data, dict) and "value" in field_data:
                    value = field_data["value"]
                    if value and value != "[UNKNOWN]":
                        loi_content_parts.append(f"{field_name}: {value}")
                elif isinstance(field_data, str):
                    loi_content_parts.append(f"{field_name}: {field_data}")
            
            loi_content = "\n".join(loi_content_parts)
            logger.info(f"[{session_id}] Created LOI content from {len(found_fields)} found fields")
        structured_fields = final_data.get("final_structured_fields", {})
        
        # Generate comprehensive SPA using the restored system
        spa_content, metadata = generator.generate_complete_spa_markdown(
            loi_content=loi_content,
            structured_fields=structured_fields,
            session_id=session_id
        )
        
        # Save the SPA files
        output_files = generator.save_spa_markdown(spa_content, metadata, session_id)
        
        logger.info(f"[{session_id}] ✅ Comprehensive SPA generation completed using restored kattapa system")
        
        return {
            "status": "success",
            "output_files": output_files,
            "statistics": metadata
        }
        
    except Exception as e:
        logger.error(f"Failed to generate SPA from clean data: {str(e)}")
        raise

def calculate_estimated_time(session: Dict[str, Any]) -> str:
    """
    Calculate estimated remaining time based on current progress
    """
    if session["status"] == "completed":
        return "0 minutes"
    elif session["status"] == "failed":
        return "N/A"
    
    progress = session["progress"]
    
    if progress < 30:
        return "3-4 minutes"
    elif progress < 60:
        return "2-3 minutes"
    elif progress < 90:
        return "1-2 minutes"
    else:
        return "< 1 minute"

async def run_spa_generation_from_sync_session(spa_session_id: str, sync_session_id: str):
    """
    Run SPA generation using data from the synchronous flow session
    """
    spa_session = redis_service.get_spa_session(spa_session_id)
    if not spa_session:
        raise Exception(f"SPA session {spa_session_id} not found")
    sync_session = redis_service.get_sync_flow_session(sync_session_id)
    if not sync_session:
        raise Exception(f"Sync session {sync_session_id} not found")
    
    try:
        # Step 1: Load prepared data
        spa_session["status"] = "loading_data"
        spa_session["current_step"] = "Loading prepared data from synchronous flow"
        spa_session["progress"] = 10
        
        logger.info(f"[{spa_session_id}] Loading data from sync session {sync_session_id}")
        
        # Load final data from sync session
        final_file = sync_session.get("final_file")
        logger.info(f"[{spa_session_id}] Sync session final_file: {final_file}")
        
        # FORCE use of final_input files instead of sync session final_file
        # This ensures we always use the consolidated data structure
        final_data_dir = os.path.join(os.path.dirname(__file__), "final_data")
        pattern = f"final_input_{sync_session_id}_*.json"
        import glob
        matching_files = glob.glob(os.path.join(final_data_dir, pattern))
        
        if matching_files:
            # Always use the most recent final_input file
            final_file = max(matching_files, key=os.path.getmtime)
            logger.info(f"[{spa_session_id}] OVERRIDE: Using final_input file: {final_file}")
        elif final_file and os.path.exists(final_file):
            # Only fall back to sync session file if no final_input files exist
            logger.warning(f"[{spa_session_id}] No final_input files found, using sync session file: {final_file}")
        else:
            # Last resort fallback
            final_file = os.path.join(FINAL_DRAFTING_INPUT_DIR, f"final_drafting_input_{sync_session_id}.json")
            logger.error(f"[{spa_session_id}] No valid files found, using fallback: {final_file}")
        
        logger.info(f"[{spa_session_id}] Loading from final file: {final_file}")
        with open(final_file, "r") as f:
            final_data = json.load(f)
        
        # Debug the loaded data structure
        logger.info(f"[{spa_session_id}] Loaded data keys: {list(final_data.keys())}")
        if 'found_fields' in final_data:
            logger.info(f"[{spa_session_id}] Found fields count: {len(final_data['found_fields'])}")
        else:
            logger.warning(f"[{spa_session_id}] No 'found_fields' key in loaded data!")
        
        spa_session["steps_completed"].append("data_loading")
        logger.info(f"[{spa_session_id}] ✅ Data loaded from sync session")
        
        # Step 2: Generate SPA using threaded generation (non-blocking)
        spa_session["status"] = "generating"
        spa_session["current_step"] = "Generating comprehensive SPA document"
        spa_session["progress"] = 30
        redis_service.set_spa_session(spa_session_id, spa_session)
        
        logger.info(f"[{spa_session_id}] Starting SPA generation in background thread")
        
        # Start SPA generation in a separate thread to avoid blocking the API
        generation_thread = threading.Thread(
            target=run_spa_generation_in_thread,
            args=(final_data, spa_session_id),
            daemon=True
        )
        generation_thread.start()
        
        logger.info(f"[{spa_session_id}] SPA generation thread started successfully")
        
        # Update sync session status to indicate generation is in progress
        sync_session["status"] = "spa_generation_in_progress"
        sync_session["spa_session_id"] = spa_session_id
        sync_session["progress"] = 30
        redis_service.set_sync_flow_session(sync_session_id, sync_session)
        
    except Exception as e:
        logger.error(f"[{spa_session_id}] ❌ SPA generation failed: {str(e)}")
        spa_session["status"] = "failed"
        spa_session["error"] = str(e)
        spa_session["current_step"] = f"Failed: {str(e)}"
        redis_service.set_spa_session(spa_session_id, spa_session)
        
        # Update sync session status
        sync_session["status"] = "spa_generation_failed"
        sync_session["error"] = str(e)
        redis_service.set_sync_flow_session(sync_session_id, sync_session)


@app.get("/api/spa-status/{session_id}", response_model=SPAGenerationStatusResponse)
async def get_spa_generation_status(session_id: str):
    """
    📊 **SPA Generation Status API - Updated for Incremental Generation**
    
    Get real-time progress from incremental session tracking.
    
    **Perfect for:**
    - 📈 Progress bars and completion indicators
    - 🔄 Real-time status updates
    - 📊 Section-by-section progress tracking
    - ⏱️ Estimated completion times
    
    **Returns:**
    - Overall generation status from Redis session
    - Progress percentage from incremental tracking
    - Detailed status for each section based on session data
    - Real completion times from incremental generation
    """
    try:
        # First try to get session data from Redis (new incremental method)
        session = redis_service.get_spa_session(session_id)
        
        if session and "completed_sections" in session:
            # Use new incremental session data
            total_sections = session.get("total_sections", 15)
            sections_completed_list = session.get("sections_completed", [])
            completed_sections_data = session.get("completed_sections", {})
            
            # Build section status list from incremental data
            sections_status = []
            for i in range(1, total_sections + 1):
                section_num = str(i)
                
                if section_num in completed_sections_data:
                    # Section completed in incremental generation
                    section_info = completed_sections_data[section_num]
                    sections_status.append({
                        "section": section_num,
                        "title": section_info["title"],
                        "status": "completed",
                        "clauses_done": section_info["clauses_count"],
                        "clauses_total": section_info["clauses_count"],
                        "start_time": section_info["completed_at"],
                        "completion_time": section_info["completed_at"],
                        "estimated_words": section_info["clauses_count"] * 80,  # Rough estimate
                        "actual_words": None  # Could be calculated from file
                    })
                else:
                    # Section not yet completed
                    sections_status.append({
                        "section": section_num,
                        "title": f"Section {section_num}",
                        "status": "pending",
                        "clauses_done": 0,
                        "clauses_total": 5,  # Default estimate
                        "start_time": None,
                        "completion_time": None,
                        "estimated_words": 400,
                        "actual_words": None
                    })
            
            # Calculate progress
            completed_count = len(sections_completed_list)
            progress_percentage = int((completed_count / total_sections) * 100) if total_sections > 0 else 0
            
            # Determine overall status
            session_status = session.get("status", "processing")
            if session_status == "completed":
                overall_status = GenerationStatus.COMPLETED
            elif session_status == "failed":
                overall_status = GenerationStatus.FAILED
            elif completed_count == 0:
                overall_status = GenerationStatus.INITIALIZING
            else:
                overall_status = GenerationStatus.GENERATING
            
            return SPAGenerationStatusResponse(
                session_id=session_id,
                overall_status=overall_status,
                progress=SPAProgress(
                    sections_completed=completed_count,
                    sections_total=total_sections,
                    current_section=str(completed_count + 1) if completed_count < total_sections else str(total_sections),
                    current_section_title=f"Section {completed_count + 1}" if completed_count < total_sections else "Completed",
                    progress_percentage=progress_percentage,
                    estimated_completion_time=calculate_estimated_time(session)
                ),
                sections_status=sections_status,
                last_updated=session.get("completion_time") or session.get("start_time", "")
            )
        
        else:
            # Fallback to file-based checking (legacy method)
            session_dir = Path("generated_spas") / session_id
            sections_dir = session_dir / "sections"
            
            if not session_dir.exists():
                raise HTTPException(status_code=404, detail="Session not found")
            
            # Count existing section files
            section_files = list(sections_dir.glob("section_*.md")) if sections_dir.exists() else []
            completed_sections = len(section_files)
            total_sections = 15  # Use actual count from incremental generation
            
            # Generate basic section status list
            sections_status = []
            section_titles = [
                "DEFINITIONS AND INTERPRETATION", "PURCHASE AND SALE", "CONDITIONS",
                "REPRESENTATIONS", "CLOSING", "WARRANTIES", "GUARANTOR WARRANTIES", "BUYER WARRANTIES",
                "CARVE OUT", "UNDERTAKINGS", "GUARANTEES", "COMPENSATION", "TAX COVENANT", "PAYMENT", "MISCELLANEOUS"
            ]
            
            for i in range(total_sections):
                section_num = str(i + 1)
                section_title = section_titles[i] if i < len(section_titles) else f"Section {i+1}"
                
                # Check if section file exists
                section_file = sections_dir / f"section_{int(section_num):02d}_{section_title.replace(' ', '_').lower()}.md"
                
                if section_file.exists():
                    status = "completed"
                    clauses_done = 5
                    completion_time = datetime.fromtimestamp(section_file.stat().st_mtime).isoformat()
                else:
                    status = "pending"
                    clauses_done = 0
                    completion_time = None
                
                sections_status.append({
                    "section": section_num,
                    "title": section_title,
                    "status": status,
                    "clauses_done": clauses_done,
                    "clauses_total": 5,
                    "start_time": completion_time,
                    "completion_time": completion_time,
                    "estimated_words": 400,
                    "actual_words": None
                })
            
            # Determine overall status
            if completed_sections == 0:
                overall_status = GenerationStatus.INITIALIZING
            elif completed_sections == total_sections:
                overall_status = GenerationStatus.COMPLETED
            else:
                overall_status = GenerationStatus.GENERATING
            
            # Calculate progress
            progress_percentage = int((completed_sections / total_sections) * 100) if total_sections > 0 else 0
            
            return SPAGenerationStatusResponse(
                session_id=session_id,
                overall_status=overall_status,
                progress=SPAProgress(
                    sections_completed=completed_sections,
                    sections_total=total_sections,
                    current_section=str(completed_sections + 1) if completed_sections < total_sections else str(total_sections),
                    current_section_title=f"Section {completed_sections + 1}" if completed_sections < total_sections else "Completed",
                    progress_percentage=progress_percentage,
                    estimated_completion_time=f"{(total_sections - completed_sections) * 2}-{(total_sections - completed_sections) * 3} minutes" if completed_sections < total_sections else "Completed"
                ),
                sections_status=sections_status,
                last_updated=datetime.now().isoformat()
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get SPA status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get SPA status: {str(e)}")

@app.get("/api/spa-sections/{session_id}", response_model=SPASectionResponse)
async def get_spa_sections(
    session_id: str,
    include_pending: bool = False,
    section_number: Optional[str] = None
):
    """
    📄 **SPA Section Content API**
    
    Get actual content by reading generated section files.
    
    **Perfect for:**
    - 📖 Displaying completed sections with full content
    - 🔍 Section-by-section content preview
    - 📊 Word counts based on actual files
    - 🎯 Targeted section retrieval
    
    **Parameters:**
    - `include_pending`: Include sections that haven't been generated yet
    - `section_number`: Get specific section only (e.g., "1", "4", "12")
    
    **Returns:**
    - Complete section content read from actual files
    - Real word counts and file sizes
    - Generation timestamps from file metadata
    """
    try:
        # Check if session directory exists
        session_dir = Path("generated_spas") / session_id
        sections_dir = session_dir / "sections"
        
        if not session_dir.exists():
            raise HTTPException(status_code=404, detail="Session not found")
        
        if not sections_dir.exists():
            raise HTTPException(status_code=404, detail="Sections directory not found")
        
        sections_content = []
        total_word_count = 0
        completed_sections = 0
        missing_sections = []
        
        section_titles = [
            "DEFINITIONS AND INTERPRETATION", "PURCHASE AND SALE", "CONDITIONS",
            "REPRESENTATIONS", "CLOSING", "WARRANTIES", "GUARANTOR WARRANTIES", "BUYER WARRANTIES",
            "CARVE OUT", "UNDERTAKINGS", "GUARANTEES", "COMPENSATION", "TAX COVENANT", "PAYMENT", "MISCELLANEOUS"
        ]
        
        total_sections = 15
        
        for i in range(total_sections):
            section_num = str(i + 1)
            section_num_padded = f"{i + 1:02d}"  # This creates "01", "02", etc.
            
            # Create file paths - prioritize zero-padded format since that's what actually exists
            section_file_padded = sections_dir / f"section_{section_num_padded}.md"
            section_file = sections_dir / f"section_{section_num}.md"
            
            section_title = section_titles[i] if i < len(section_titles) else f"Section {i+1}"
            
            # Filter by specific section if requested
            if section_number:
                # Handle both padded and non-padded section numbers in the request
                requested_num = section_number.zfill(2)  # Convert "2" to "02"
                current_num_padded = section_num_padded
                current_num = section_num
                
                # Match against both formats
                if (requested_num != current_num_padded and 
                    section_number != current_num and 
                    section_number != current_num_padded):
                    continue
            
            # Debug logging
            print(f"DEBUG: Checking section {section_num} (padded: {section_num_padded})")
            print(f"DEBUG: section_file_padded path: {section_file_padded}")
            print(f"DEBUG: section_file path: {section_file}")
            print(f"DEBUG: sections_dir exists: {sections_dir.exists()}")
            print(f"DEBUG: section_file_padded exists: {section_file_padded.exists()}")
            print(f"DEBUG: section_file exists: {section_file.exists()}")
            
            # Check which file exists - prefer zero-padded version
            actual_file = None
            if section_file_padded.exists():
                actual_file = section_file_padded
            elif section_file.exists():
                actual_file = section_file
            
            section_dict = {
                "section": section_num,
                "title": section_title,
                "status": "pending",
                "content": None,
                "clauses": [],
                # 'word_count' and 'estimated_pages' will be set if content is present
            }
            
            if actual_file and actual_file.exists():
                try:
                    # Read actual file content
                    with open(actual_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    # Skip empty or placeholder files (7 bytes typically means just "PENDING" or similar)
                    if not content.strip() or content.strip().upper() == "PENDING":
                        missing_sections.append(section_num)
                        section_dict["error"] = "Section file is empty or pending."
                        sections_content.append(section_dict)
                        continue
                    word_count = len(content.split())
                    total_word_count += word_count
                    completed_sections += 1
                    section_dict["status"] = "completed"
                    section_dict["content"] = content
                    section_dict["word_count"] = word_count
                    # Optionally estimate pages (e.g., 300 words per page)
                    section_dict["estimated_pages"] = round(word_count / 300, 2)
                    # Optionally parse clauses (empty for now)
                    section_dict["clauses"] = []
                    sections_content.append(section_dict)
                except Exception as e:
                    missing_sections.append(section_num)
                    section_dict["error"] = f"Error reading section file: {str(e)}"
                    sections_content.append(section_dict)
            else:
                missing_sections.append(section_num)
                sections_content.append(section_dict)
        # If all requested sections are missing, return 404
        if len(missing_sections) == total_sections:
            raise HTTPException(status_code=404, detail="No SPA sections found for this session.")
        from datetime import datetime
        return {
            "session_id": session_id,
            "sections": sections_content,
            "total_sections": total_sections,
            "completed_sections": completed_sections,
            "total_word_count": total_word_count,
            "estimated_final_pages": None,
            "last_updated": datetime.now()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get SPA sections: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get SPA sections: {str(e)}")

# Initialize analyzers
dynamic_field_detector = DynamicMissingFieldDetector()
loi_completeness_analyzer = LOICompletenessAnalyzer()

@app.get("/api/file/{file_id}")
async def get_uploaded_pdf(file_id: str, location: Optional[str] = None):
    """
    Get uploaded PDF file from uploads or uploads/temp directories.
    Returns both files if found in both locations.
    Use ?location=uploads or ?location=uploads/temp to download specific file.
    """
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
    uploads_temp_dir = os.path.join(uploads_dir, "temp")
    
    found_files = []
    
    # Search in uploads directory
    uploads_file_path = os.path.join(uploads_dir, f"{file_id}.pdf")
    if os.path.exists(uploads_file_path):
        found_files.append({
            "path": uploads_file_path,
            "location": "uploads",
            "filename": os.path.basename(uploads_file_path)
        })
    else:
        # Try to find any file with this file_id and .pdf extension in uploads (case-insensitive)
        for fname in os.listdir(uploads_dir):
            if fname.lower().startswith(file_id.lower()) and fname.lower().endswith('.pdf'):
                found_files.append({
                    "path": os.path.join(uploads_dir, fname),
                    "location": "uploads",
                    "filename": fname
                })
                break
    
    # Search in uploads/temp directory
    if os.path.exists(uploads_temp_dir):
        temp_file_path = os.path.join(uploads_temp_dir, f"{file_id}.pdf")
        if os.path.exists(temp_file_path):
            found_files.append({
                "path": temp_file_path,
                "location": "uploads/temp",
                "filename": os.path.basename(temp_file_path)
            })
        else:
            # Try to find any file with this file_id and .pdf extension in temp (case-insensitive)
            for fname in os.listdir(uploads_temp_dir):
                if fname.lower().startswith(file_id.lower()) and fname.lower().endswith('.pdf'):
                    found_files.append({
                        "path": os.path.join(uploads_temp_dir, fname),
                        "location": "uploads/temp",
                        "filename": fname
                    })
                    break
    
    if not found_files:
        raise HTTPException(status_code=404, detail="File not found in uploads or uploads/temp directories")
    
    # If location parameter is specified, return the specific file
    if location:
        for file_info in found_files:
            if file_info["location"] == location:
                return FileResponse(
                    file_info["path"], 
                    media_type="application/pdf", 
                    filename=file_info["filename"]
                )
        raise HTTPException(status_code=404, detail=f"File not found in location: {location}")
    
    # If only one file found, return it directly
    if len(found_files) == 1:
        file_info = found_files[0]
        return FileResponse(
            file_info["path"], 
            media_type="application/pdf", 
            filename=file_info["filename"]
        )
    
    # If multiple files found, return information about both
    return JSONResponse(content={
        "message": f"Found {len(found_files)} files with file_id: {file_id}",
        "files": [
            {
                "location": file_info["location"],
                "filename": file_info["filename"],
                "download_url": f"/api/file/{file_id}?location={file_info['location']}"
            }
            for file_info in found_files
        ]
    })

@app.get("/api/list-pdfs")
async def list_pdfs():
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
    files = []
    for fname in os.listdir(uploads_dir):
        if fname.lower().endswith('.pdf'):
            files.append({
                "file_id": fname[:-4],  # remove .pdf
                "filename": fname
            })
    return JSONResponse(content={"files": files})

# Define folder paths for each file type
EXTRACTED_DOCS_DIR = os.path.join(os.path.dirname(__file__), "extracted_docs")
FINAL_DRAFTING_INPUT_DIR = os.path.join(os.path.dirname(__file__), "final_drafting_input")
MISSING_FIELDS_DIR = os.path.join(os.path.dirname(__file__), "missing_fields")
STRUCTURED_EXTRACTED_FIELDS_DIR = os.path.join(os.path.dirname(__file__), "structured_extracted_fields")

for d in [EXTRACTED_DOCS_DIR, FINAL_DRAFTING_INPUT_DIR, MISSING_FIELDS_DIR, STRUCTURED_EXTRACTED_FIELDS_DIR]:
    os.makedirs(d, exist_ok=True)
# ============================================================================
# MULTI-AGENT WORKFLOW API ENDPOINTS
# ============================================================================

@app.post("/api/validation/enhanced-questions/{session_id}")
async def get_enhanced_questions(session_id: str):
    """
    Enhanced validation with question filtering against 15 specific LOI fields
    """
    try:
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Import our multi-agent components
        from agents.question_filter_agent import QuestionFilterAgent
        from agents.validation_agent import ValidationAgent
        
        # Get validation state from session
        validation_state = session.get("validation_state")
        if not validation_state:
            raise HTTPException(status_code=400, detail="Validation not completed. Run validation first.")
        
        # Convert dictionary back to ValidationState object
        from agents.validation_agent import ValidationState, ValidationResult, FieldStatus, DocumentStructure
        
        # Convert found_fields and missing_fields back to ValidationResult objects
        found_fields = []
        for field_data in validation_state.get("found_fields", []):
            found_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        missing_fields = []
        for field_data in validation_state.get("missing_fields", []):
            missing_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        # Create ValidationState object
        validation_state_obj = ValidationState(
            document_id=session_id,
            extracted_metadata=validation_state.get("extracted_metadata", {}),
            expected_fields=validation_state.get("expected_fields", []),
            found_fields=found_fields,
            missing_fields=missing_fields,
            document_structure=DocumentStructure(),
            validation_timestamp=validation_state.get("validation_timestamp", "")
        )
        
        # Initialize question filter agent
        question_filter_agent = QuestionFilterAgent()
        
        # Filter questions against 15 specific fields
        question_filter_state = await question_filter_agent.filter_questions(validation_state_obj)
        
        # Update session with filtered questions
        session["question_filter_state"] = remove_bytes(question_filter_state.dict())
        session["enhanced_questions"] = remove_bytes(question_filter_state.filtered_questions)
        redis_service.set_sync_flow_session(session_id, session)
        
        return {
            "status": "success",
            "session_id": session_id,
            "filtered_questions": question_filter_state.filtered_questions,
            "total_filtered_questions": len(question_filter_state.filtered_questions),
            "total_missing_fields": len(validation_state.get("missing_fields", [])),
            "filtering_criteria": "15 specific LOI fields",
            "next_step": "Get questions using /api/validation/questions/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"Error in enhanced questions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/validation/secondary-upload/{session_id}")
async def secondary_document_upload(
    session_id: str,
    files: List[UploadFile] = File(...),
    user_response: str = Form(...),
    target_fields: Optional[str] = Form(None)
):
    """
    Handle secondary document upload when user answers "YES" to questions
    """
    try:
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Import our multi-agent components
        from agents.user_interaction_agent import UserInteractionAgent
        
        # Get question filter state
        question_filter_state = session.get("question_filter_state")
        if not question_filter_state:
            raise HTTPException(status_code=400, detail="Question filtering not completed. Run enhanced questions first.")
        
        # Convert dictionary back to QuestionFilterState object
        from agents.question_filter_agent import QuestionFilterState, UIQuestion, QuestionType
        from agents.validation_agent import ValidationState, ValidationResult, FieldStatus, DocumentStructure
        
        # Convert filtered questions back to UIQuestion objects
        filtered_questions = []
        for q_data in question_filter_state.get("filtered_questions", []):
            filtered_questions.append(UIQuestion(
                field_name=q_data['field_name'],
                question_text=q_data['question_text'],
                question_type=QuestionType(q_data['question_type']),
                field_description=q_data['field_description'],
                is_required=q_data.get('is_required', True),
                placeholder=q_data.get('placeholder'),
                options=q_data.get('options')
            ))
        
        # Create QuestionFilterState object
        question_filter_state_obj = QuestionFilterState(
            original_validation_state=ValidationState(
                document_id=session_id,
                extracted_metadata={},
                expected_fields=[],
                found_fields=[],
                missing_fields=[],
                document_structure=DocumentStructure(),
                validation_timestamp=""
            ),
            missing_fields=[],
            filtered_questions=filtered_questions,
            question_set=question_filter_state.get("question_set", []),
            filter_timestamp=question_filter_state.get("filter_timestamp", ""),
            user_response=None
        )
        
        # Initialize user interaction agent
        user_interaction_agent = UserInteractionAgent()
        
        # Process user response
        user_interaction_state = await user_interaction_agent.process_user_response(
            question_filter_state_obj, user_response
        )
        
        # Process uploaded files
        uploaded_files = []
        for file in files:
            # Save file to temporary location
            file_id = str(uuid.uuid4())
            file_extension = os.path.splitext(file.filename or "")[1].lower()
            stored_filename = f"{file_id}{file_extension}"
            
            upload_dir = "uploads/temp"
            os.makedirs(upload_dir, exist_ok=True)
            file_path = os.path.join(upload_dir, stored_filename)
            
            # Save file
            content = await file.read()
            with open(file_path, "wb") as buffer:
                buffer.write(content)
            
            file_info = {
                "file_id": file_id,
                "filename": file.filename or "unknown",
                "file_path": file_path,
                "file_size": len(content),
                "content_type": file.content_type
            }
            uploaded_files.append(file_info)
        
        # Process document uploads
        for file_info in uploaded_files:
            user_interaction_state = await user_interaction_agent.process_document_upload(
                user_interaction_state, file_info
            )
        
        # Update session with dictionary representation
        session["user_interaction_state"] = remove_bytes(user_interaction_state.model_dump())
        session["secondary_upload_completed"] = True
        redis_service.set_sync_flow_session(session_id, session)
        
        return {
            "status": "success",
            "session_id": session_id,
            "message": "Secondary document uploaded successfully",
            "uploaded_files": [
                {
                    "file_id": f["file_id"],
                    "filename": f["filename"],
                    "file_size": f["file_size"],
                    "target_fields": target_fields.split(",") if target_fields else []
                }
                for f in uploaded_files
            ],
            "user_response": user_response,
            "next_step": "Process secondary validation using /api/validation/secondary-process/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"Error in secondary upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/validation/secondary-process/{session_id}")
async def process_secondary_validation(session_id: str):
    """
    Process uploaded secondary documents and extract missing field data
    """
    try:
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Import our multi-agent components
        from agents.secondary_validation_agent import SecondaryValidationAgent
        
        # Get required states
        user_interaction_state = session.get("user_interaction_state")
        validation_state = session.get("validation_state")
        
        if not user_interaction_state or not validation_state:
            raise HTTPException(status_code=400, detail="Secondary upload not completed. Upload documents first.")
        
        # Convert dictionaries back to objects
        from agents.user_interaction_agent import UserInteractionState, UploadedDocument, UploadStatus
        from agents.validation_agent import ValidationState, ValidationResult, FieldStatus, DocumentStructure
        from agents.question_filter_agent import QuestionFilterState, UIQuestion, QuestionType
        
        # Convert user_interaction_state dictionary back to object
        if user_interaction_state.get("uploaded_document"):
            uploaded_doc = UploadedDocument(
                file_id=user_interaction_state["uploaded_document"]["file_id"],
                filename=user_interaction_state["uploaded_document"]["filename"],
                file_path=user_interaction_state["uploaded_document"]["file_path"],
                file_size=user_interaction_state["uploaded_document"]["file_size"],
                upload_timestamp=user_interaction_state["uploaded_document"]["upload_timestamp"],
                status=UploadStatus(user_interaction_state["uploaded_document"]["status"]),
                validation_result=user_interaction_state["uploaded_document"].get("validation_result"),
                extracted_text=user_interaction_state["uploaded_document"].get("extracted_text"),
                error_message=user_interaction_state["uploaded_document"].get("error_message")
            )
        else:
            uploaded_doc = None
        
        # Convert question_filter_state dictionary back to object
        qf_state = user_interaction_state.get("question_filter_state", {})
        filtered_questions = []
        for q_data in qf_state.get("filtered_questions", []):
            filtered_questions.append(UIQuestion(
                field_name=q_data['field_name'],
                question_text=q_data['question_text'],
                question_type=QuestionType(q_data['question_type']),
                field_description=q_data['field_description'],
                is_required=q_data.get('is_required', True),
                placeholder=q_data.get('placeholder'),
                options=q_data.get('options')
            ))
        
        question_filter_state_obj = QuestionFilterState(
            original_validation_state=ValidationState(
                document_id=session_id,
                extracted_metadata={},
                expected_fields=[],
                found_fields=[],
                missing_fields=[],
                document_structure=DocumentStructure(),
                validation_timestamp=""
            ),
            missing_fields=[],
            filtered_questions=filtered_questions,
            question_set=qf_state.get("question_set", []),
            filter_timestamp=qf_state.get("filter_timestamp", ""),
            user_response=qf_state.get("user_response")
        )
        
        user_interaction_state_obj = UserInteractionState(
            question_filter_state=question_filter_state_obj,
            user_response=user_interaction_state["user_response"],
            uploaded_document=uploaded_doc,
            upload_timestamp=user_interaction_state["upload_timestamp"],
            processing_status=user_interaction_state["processing_status"]
        )
        
        # Convert validation_state dictionary back to object
        found_fields = []
        for field_data in validation_state.get("found_fields", []):
            found_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        missing_fields = []
        for field_data in validation_state.get("missing_fields", []):
            missing_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        validation_state_obj = ValidationState(
            document_id=validation_state.get("document_id", session_id),
            extracted_metadata=validation_state.get("extracted_metadata", {}),
            expected_fields=validation_state.get("expected_fields", []),
            found_fields=found_fields,
            missing_fields=missing_fields,
            document_structure=DocumentStructure(),
            validation_timestamp=validation_state.get("validation_timestamp", "")
        )
        
        # Initialize secondary validation agent
        secondary_validation_agent = SecondaryValidationAgent()
        
        # Process secondary validation
        secondary_validation_state = await secondary_validation_agent.validate_uploaded_document(
            user_interaction_state_obj, validation_state_obj
        )
        
        # Update session
        session["secondary_validation_state"] = remove_bytes(secondary_validation_state.model_dump())
        session["secondary_validation_completed"] = True
        redis_service.set_sync_flow_session(session_id, session)
        
        return {
            "status": "success",
            "session_id": session_id,
            "secondary_validation_results": {
                "newly_found_fields": [field.field_name for field in secondary_validation_state.secondary_validation_state.found_fields],
                "still_missing_fields": [field.field_name for field in secondary_validation_state.secondary_validation_state.missing_fields],
                "extraction_metrics": {
                    "documents_processed": 1,
                    "fields_found": len(secondary_validation_state.secondary_validation_state.found_fields),
                    "fields_missing": len(secondary_validation_state.secondary_validation_state.missing_fields)
                },
                "qa_detection": {
                    "patterns_detected": secondary_validation_state.qa_patterns_detected,
                    "mappings_found": len(secondary_validation_state.qa_mappings),
                    "qa_mappings": secondary_validation_state.qa_mappings
                }
            },
            "next_step": "Consolidate data using /api/validation/consolidate/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"Error in secondary validation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/validation/consolidate/{session_id}")
async def consolidate_data(session_id: str):
    """
    Merge original validation results with secondary validation results
    If secondary validation is not completed, proceed with only original validation
    """
    try:
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Import our multi-agent components
        from agents.data_consolidation_agent import DataConsolidationAgent
        
        # Get required states
        validation_state = session.get("validation_state")
        secondary_validation_state = session.get("secondary_validation_state")
        
        if not validation_state:
            raise HTTPException(status_code=400, detail="Primary validation not completed.")
        
        # Convert dictionaries back to objects
        from agents.validation_agent import ValidationState, ValidationResult, FieldStatus, DocumentStructure
        from agents.secondary_validation_agent import SecondaryValidationState
        from agents.user_interaction_agent import UserInteractionState, UploadedDocument, UploadStatus
        from agents.question_filter_agent import QuestionFilterState, UIQuestion, QuestionType
        
        # Convert validation_state dictionary back to object
        found_fields = []
        for field_data in validation_state.get("found_fields", []):
            found_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        missing_fields = []
        for field_data in validation_state.get("missing_fields", []):
            missing_fields.append(ValidationResult(
                field_name=field_data['field_name'],
                expected_value=field_data['expected_value'],
                extracted_value=field_data['extracted_value'],
                confidence=field_data['confidence'],
                status=FieldStatus(field_data['status']),
                reasoning=field_data['reasoning'],
                source_section=field_data['source_section'],
                user_input=field_data['user_input']
            ))
        
        validation_state_obj = ValidationState(
            document_id=validation_state.get("document_id", session_id),
            extracted_metadata=validation_state.get("extracted_metadata", {}),
            expected_fields=validation_state.get("expected_fields", []),
            found_fields=found_fields,
            missing_fields=missing_fields,
            document_structure=DocumentStructure(),
            validation_timestamp=validation_state.get("validation_timestamp", "")
        )
        
        # Handle secondary validation state - create empty one if not present
        if not secondary_validation_state:
            logger.info("Secondary validation not completed. Proceeding with only original validation data.")
            
            # Create empty secondary validation state
            secondary_validation_state_obj = SecondaryValidationState(
                original_validation_state=validation_state_obj,
                user_interaction_state=UserInteractionState(
                    question_filter_state=QuestionFilterState(
                        original_validation_state=validation_state_obj,
                        missing_fields=[],
                        filtered_questions=[],
                        question_set=[],
                        filter_timestamp="",
                        user_response="no"
                    ),
                    user_response="no",
                    uploaded_document=None,
                    upload_timestamp="",
                    processing_status="skipped"
                ),
                uploaded_document=None,
                target_missing_fields=[],
                secondary_extracted_metadata={},
                secondary_validation_state=ValidationState(
                    document_id=f"{session_id}_secondary",
                    extracted_metadata={},
                    expected_fields=[],
                    found_fields=[],  # Empty array
                    missing_fields=[],  # Empty array
                    document_structure=DocumentStructure(),
                    validation_timestamp=""
                ),
                secondary_timestamp="",
                qa_patterns_detected=False,
                qa_mappings={}
            )
        else:
            # Convert secondary_validation_state dictionary back to object
            secondary_found_fields = []
            for field_data in secondary_validation_state.get("secondary_validation_state", {}).get("found_fields", []):
                secondary_found_fields.append(ValidationResult(
                    field_name=field_data['field_name'],
                    expected_value=field_data['expected_value'],
                    extracted_value=field_data['extracted_value'],
                    confidence=field_data['confidence'],
                    status=FieldStatus(field_data['status']),
                    reasoning=field_data['reasoning'],
                    source_section=field_data['source_section'],
                    user_input=field_data['user_input']
                ))
            
            secondary_missing_fields = []
            for field_data in secondary_validation_state.get("secondary_validation_state", {}).get("missing_fields", []):
                secondary_missing_fields.append(ValidationResult(
                    field_name=field_data['field_name'],
                    expected_value=field_data['expected_value'],
                    extracted_value=field_data['extracted_value'],
                    confidence=field_data['confidence'],
                    status=FieldStatus(field_data['status']),
                    reasoning=field_data['reasoning'],
                    source_section=field_data['source_section'],
                    user_input=field_data['user_input']
                ))
            
            secondary_validation_state_obj = SecondaryValidationState(
                original_validation_state=validation_state_obj,
                user_interaction_state=UserInteractionState(
                    question_filter_state=QuestionFilterState(
                        original_validation_state=validation_state_obj,
                        missing_fields=[],
                        filtered_questions=[],
                        question_set=[],
                        filter_timestamp="",
                        user_response="yes"
                    ),
                    user_response="yes",
                    uploaded_document=None,
                    upload_timestamp="",
                    processing_status="completed"
                ),
                uploaded_document=UploadedDocument(
                    file_id="temp",
                    filename="temp",
                    file_path="temp",
                    file_size=0,
                    upload_timestamp="",
                    status=UploadStatus.COMPLETED
                ),
                target_missing_fields=secondary_validation_state.get("target_missing_fields", []),
                secondary_extracted_metadata=secondary_validation_state.get("secondary_extracted_metadata", {}),
                secondary_validation_state=ValidationState(
                    document_id=f"{session_id}_secondary",
                    extracted_metadata=secondary_validation_state.get("secondary_extracted_metadata", {}),
                    expected_fields=secondary_validation_state.get("target_missing_fields", []),
                    found_fields=secondary_found_fields,
                    missing_fields=secondary_missing_fields,
                    document_structure=DocumentStructure(),
                    validation_timestamp=secondary_validation_state.get("secondary_timestamp", "")
                ),
                secondary_timestamp=secondary_validation_state.get("secondary_timestamp", ""),
                qa_patterns_detected=secondary_validation_state.get("qa_patterns_detected", False),
                qa_mappings=secondary_validation_state.get("qa_mappings", {})
            )
        
        # Initialize data consolidation agent
        data_consolidation_agent = DataConsolidationAgent()
        
        # Consolidate data
        consolidation_state = await data_consolidation_agent.consolidate_data(
            validation_state_obj, secondary_validation_state_obj
        )
        
        # Update session
        session["consolidation_state"] = remove_bytes(consolidation_state.model_dump())
        session["consolidation_completed"] = True
        session["final_input_file"] = consolidation_state.final_input_path
        redis_service.set_sync_flow_session(session_id, session)
        
        # Determine if secondary validation was performed
        secondary_performed = secondary_validation_state is not None
        
        return {
            "status": "success",
            "session_id": session_id,
            "secondary_validation_performed": secondary_performed,
            "consolidation_results": {
                "final_fields": list(consolidation_state.consolidated_data.all_found_fields.keys()) if consolidation_state.consolidated_data else [],
                "conflict_resolution": {
                    "resolved_conflicts": len(consolidation_state.consolidated_data.all_found_fields) if consolidation_state.consolidated_data else 0,
                    "preferred_original": len([f for f in consolidation_state.consolidated_data.original_found_fields.values()]) if consolidation_state.consolidated_data else 0,
                    "preferred_secondary": len([f for f in consolidation_state.consolidated_data.secondary_found_fields.values()]) if consolidation_state.consolidated_data else 0
                },
                "completion_stats": {
                    "total_fields": consolidation_state.consolidated_data.total_fields if consolidation_state.consolidated_data else 0,
                    "found_fields": consolidation_state.consolidated_data.found_fields_count if consolidation_state.consolidated_data else 0,
                    "missing_fields": len(consolidation_state.consolidated_data.still_missing_fields) if consolidation_state.consolidated_data else 0,
                    "completion_rate": consolidation_state.consolidated_data.completion_rate if consolidation_state.consolidated_data else 0.0
                }
            },
            "final_file": consolidation_state.final_input_path,
            "next_step": "Prepare drafting using /api/prepare-drafting/{session_id}"
        }
        
    except Exception as e:
        logger.error(f"Error in data consolidation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))




@app.post("/api/chat")
async def chat_with_context(session_id: Optional[str] = Form(None), user_message: str = Form("")):
    """
    Conversational, context-aware legal chatbot endpoint.
    """
    greeting = "Hello! I'm your legal drafting assistant. What type of document would you like to draft today? (e.g., Contract, NDA, Service Agreement, etc.)"
    # 2. Load LOI extracted fields only if session_id is provided
    loi_fields = {}
    if session_id:
        loi_fields_path = f"generated_spas/{session_id}/structured_extracted_fields_{session_id}.json"
        if not os.path.exists(loi_fields_path):
            loi_fields_path = "structured_extracted_fields.json"  # fallback
        if os.path.exists(loi_fields_path):
            with open(loi_fields_path, "r") as f:
                loi_fields = json.load(f)
    # 3. Load SPA markdown only if session_id is provided
    spa_md = ""
    if session_id:
        spa_md_path = f"generated_spas/{session_id}/SPA_{session_id}.md"
        if os.path.exists(spa_md_path):
            with open(spa_md_path, "r") as f:
                spa_md = f.read()[:3000]
    # 4. Load section-wise clauses only if session_id is provided
    section_clauses_text = ""
    if session_id:
        sections_dir = f"generated_spas/{session_id}/sections"
        section_clauses = []
        for i in range(1, 3):
            section_path = os.path.join(sections_dir, f"section_{i:02d}.md")
            if os.path.exists(section_path):
                with open(section_path, "r") as f:
                    section_clauses.append(f.read()[:1500])
        section_clauses_text = "\n---\n".join(section_clauses)

    # 5. Build the system prompt (use base_system_prompt + conversational wrapper)
    conversational_intro = (
        "You are a friendly, expert legal drafting assistant. Use the provided context from the Letter of Intent (LOI), the drafted Share Purchase Agreement (SPA), and section-wise clauses to answer the user's questions. Speak like a human lawyer—be concise, clear, and supportive. If you don't know something, say so honestly.\n\n"
    )
    try:
        from prompts.base_system_prompt import BASE_SYSTEM_PROMPT
    except Exception:
        BASE_SYSTEM_PROMPT = ""
    system_prompt = conversational_intro + BASE_SYSTEM_PROMPT

    # 6. Build the context block
    context_block = (
        f"LOI Data: {json.dumps(loi_fields, indent=2)}\n\n" if loi_fields else ""
    )
    if spa_md:
        context_block += f"SPA Draft (excerpt):\n{spa_md}\n\n"
    if section_clauses_text:
        context_block += f"Section Clauses (excerpts):\n{section_clauses_text}\n\n"

    # 7. Build the messages for the LLM
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": greeting}
    ]
    if user_message.strip():
        messages.append({"role": "user", "content": f"{context_block}User: {user_message}\n\nPlease answer in a friendly, conversational, and professional manner."})

    # 8. If no user message, return the greeting as the answer
    if not user_message.strip():
        return {"answer": greeting, "thinking": False}

    # 9. Call OpenAI GPT-3.5 Turbo
    try:
        from services.openai_client import OpenAIClient
        openai_client = OpenAIClient()
        # Indicate to frontend that the assistant is thinking
        # (Frontend should show crawling dots while waiting for the reply)
        # This is a synchronous call, so we return 'thinking': True only while generating
        response = openai_client.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=1500,  # Increased for comprehensive clause generation
            temperature=0.2
        )
        answer = response.choices[0].message.content.strip()
        # If the answer is empty, return a dynamic fallback
        if not answer:
            answer = "I'm here to help! Could you please clarify your question or provide more details about your legal drafting needs?"
    except Exception as e:
        answer = f"Sorry, I couldn't process your request due to an internal error: {e}"

    return {"answer": answer, "thinking": False}

def _generate_individual_section_files_incrementally(orchestration_result, structured_fields, sections_dir, session_id, spa_file_md):
    """
    Generate individual section files incrementally, saving each section as it's completed
    and appending it to the main SPA file.
    """
    import os
    from datetime import datetime
    
    try:
        # Initialize main SPA file with header if it doesn't exist
        if not os.path.exists(spa_file_md):
            with open(spa_file_md, "w", encoding="utf-8") as main_file:
                main_file.write("# SHARE PURCHASE AGREEMENT\n\n")
                main_file.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                main_file.write("---\n\n")
        
        # Organize clauses by article
        article_clauses = {}
        for clause_key, clause_content in orchestration_result.generated_clauses.items():
            if "get_article_" in clause_key:
                parts = clause_key.split("_")
                if len(parts) >= 3:
                    try:
                        article_num = int(parts[2])
                        if article_num not in article_clauses:
                            article_clauses[article_num] = []
                        article_clauses[article_num].append((clause_key, clause_content))
                    except ValueError:
                        continue
        
        # Get session for progress tracking
        session = redis_service.get_spa_session(session_id)
        if not session:
            session = {"sections_completed": [], "total_sections": len(article_clauses)}
        
        total_sections = len(article_clauses)
        sections_completed = session.get("sections_completed", [])
        
        # Update session with total sections count
        session["total_sections"] = total_sections
        redis_service.set_spa_session(session_id, session)
        
        # Generate and save each section incrementally
        for i, (article_num, clauses) in enumerate(sorted(article_clauses.items())):
            try:
                logger.info(f"[{session_id}] Generating section {article_num}/{total_sections}")
                
                article_title = _get_article_title(article_num)
                section_filename = f"section_{article_num:02d}_{article_title.replace(' ', '_').lower()}.md"
                section_file_path = os.path.join(sections_dir, section_filename)
                
                # Generate section content
                section_content = f"## ARTICLE {article_num} - {article_title}\n\n"
                for clause_key, clause_content in clauses:
                    cleaned_content = _clean_clause_content(clause_content, structured_fields)
                    section_content += f"{cleaned_content}\n\n"
                
                # Save individual section file
                with open(section_file_path, "w", encoding="utf-8") as section_file:
                    section_file.write(section_content)
                
                # Append section to main SPA file
                with open(spa_file_md, "a", encoding="utf-8") as main_file:
                    main_file.write(section_content)
                    main_file.write("---\n\n")  # Section separator
                
                # Update session progress
                if session:
                    sections_completed.append(article_num)
                    session["sections_completed"] = sections_completed
                    section_progress = int((len(sections_completed) / total_sections) * 30)  # 30% of total progress for sections
                    session["progress"] = 70 + section_progress  # Start from 70% (after preparation)
                    session["current_step"] = f"Generated section {article_num}: {article_title} ({len(sections_completed)}/{total_sections})"
                    
                    # Add section completion info
                    if "completed_sections" not in session:
                        session["completed_sections"] = {}
                    session["completed_sections"][str(article_num)] = {
                        "title": article_title,
                        "filename": section_filename,
                        "completed_at": datetime.now().isoformat(),
                        "clauses_count": len(clauses)
                    }
                    
                    redis_service.set_spa_session(session_id, session)
                
                logger.info(f"[{session_id}] ✅ Section {article_num} completed and saved: {article_title}")
                
            except Exception as section_error:
                logger.error(f"[{session_id}] ❌ Failed to generate section {article_num}: {str(section_error)}")
                continue
        
        # Add final completion footer to main SPA file
        with open(spa_file_md, "a", encoding="utf-8") as main_file:
            main_file.write(f"\n\n---\n\n**Document Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            main_file.write(f"**Total Sections:** {len(sections_completed)}\n")
            main_file.write(f"**Session ID:** {session_id}\n")
        
        logger.info(f"[{session_id}] ✅ All {len(sections_completed)} sections completed and saved incrementally")
        
    except Exception as e:
        logger.error(f"[{session_id}] ❌ Failed to generate sections incrementally: {str(e)}")
        raise

def _generate_individual_section_files(orchestration_result, structured_fields, sections_dir):
    """
    Generate individual section files for each article from orchestrated clauses.
    This is now a wrapper for backward compatibility - use incremental version for new flows.
    """
    import os
    try:
        # Organize clauses by article
        article_clauses = {}
        for clause_key, clause_content in orchestration_result.generated_clauses.items():
            if "get_article_" in clause_key:
                parts = clause_key.split("_")
                if len(parts) >= 3:
                    try:
                        article_num = int(parts[2])
                        if article_num not in article_clauses:
                            article_clauses[article_num] = []
                        article_clauses[article_num].append((clause_key, clause_content))
                    except ValueError:
                        continue
        # Write each article's clauses to a separate file
        for article_num, clauses in article_clauses.items():
            article_title = _get_article_title(article_num)
            section_file = os.path.join(sections_dir, f"section_{article_num:02d}_{article_title.replace(' ', '_').lower()}.md")
            with open(section_file, "w", encoding="utf-8") as f:
                f.write(f"## ARTICLE {article_num} - {article_title}\n\n")
                for clause_key, clause_content in clauses:
                    cleaned_content = _clean_clause_content(clause_content, structured_fields)
                    f.write(f"{cleaned_content}\n\n")
    except Exception as e:
        import logging
        logging.error(f"Failed to generate individual section files: {str(e)}")

def remove_bytes(obj):
    """Recursively remove or convert non-JSON serializable objects like bytes, enums, and Pydantic models"""
    from enum import Enum
    from pydantic import BaseModel
    
    if isinstance(obj, dict):
        cleaned_dict = {}
        for k, v in obj.items():
            if isinstance(v, bytes):
                logger.warning(f"Found bytes in key '{k}', removing")
                continue
            elif isinstance(v, Enum):
                cleaned_dict[k] = v.value
            elif isinstance(v, BaseModel):
                cleaned_dict[k] = remove_bytes(v.dict())
            else:
                cleaned_dict[k] = remove_bytes(v)
        return cleaned_dict
    elif isinstance(obj, list):
        return [remove_bytes(i) for i in obj if not isinstance(i, bytes)]
    elif isinstance(obj, bytes):
        logger.warning(f"Found bytes object, removing")
        return None
    elif isinstance(obj, Enum):
        return obj.value
    elif isinstance(obj, BaseModel):
        return remove_bytes(obj.dict())
    else:
        return obj

@app.get("/api/spa-sections-progress/{session_id}")
async def get_spa_sections_progress(session_id: str):
    """
    🔄 **Real-time Section Progress API**
    
    Get detailed progress of individual SPA sections as they're generated.
    Perfect for live updates showing which sections are completed.
    """
    try:
        session = redis_service.get_spa_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get section completion details
        completed_sections = session.get("completed_sections", {})
        sections_completed = session.get("sections_completed", [])
        total_sections = session.get("total_sections", 0)
        
        # Calculate progress percentages
        if total_sections > 0:
            completion_percentage = int((len(sections_completed) / total_sections) * 100)
        else:
            completion_percentage = 0
        
        # Prepare section details for response
        section_details = []
        for article_num_str, section_info in completed_sections.items():
            section_details.append({
                "article_number": int(article_num_str),
                "title": section_info["title"],
                "filename": section_info["filename"],
                "completed_at": section_info["completed_at"],
                "clauses_count": section_info["clauses_count"],
                "status": "completed"
            })
        
        # Sort by article number
        section_details.sort(key=lambda x: x["article_number"])
        
        return {
            "session_id": session_id,
            "status": session.get("status", "unknown"),
            "overall_progress": session.get("progress", 0),
            "current_step": session.get("current_step", ""),
            "sections": {
                "total": total_sections,
                "completed": len(sections_completed),
                "completion_percentage": completion_percentage,
                "details": section_details
            },
            "timestamps": {
                "start_time": session.get("start_time"),
                "completion_time": session.get("completion_time")
            },
            "output_files": session.get("output_files", {}),
            "incremental_generation": True
        }
        
    except Exception as e:
        logger.error(f"Failed to get section progress for {session_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get section progress: {str(e)}")

def run_spa_generation_in_thread(final_data: Dict[str, Any], session_id: str):
    """
    Complete SPA generation process that runs in a separate thread
    """
    try:
        logger.info(f"[{session_id}] Starting threaded SPA generation")
        
        # Extract the LOI content from final data
        found_fields = final_data.get("found_fields", {})
        
        # Handle both old format (extracted_documents) and new format (found_fields)
        extracted_docs = final_data.get("extracted_documents", [])
        if extracted_docs:
            # Old format - use extracted_documents
            loi_content = extracted_docs[0].get("content", "")
        else:
            # New format - create LOI content from found_fields
            if not found_fields:
                raise Exception("No found_fields or extracted_documents found in final data")
            
            # Create a summary LOI content from the found fields
            loi_content_parts = []
            for field_name, field_data in found_fields.items():
                if isinstance(field_data, dict) and "value" in field_data:
                    value = field_data["value"]
                    if value and value != "[UNKNOWN]":
                        loi_content_parts.append(f"{field_name}: {value}")
                elif isinstance(field_data, str):
                    loi_content_parts.append(f"{field_name}: {field_data}")
            
            loi_content = "\n".join(loi_content_parts)
            logger.info(f"[{session_id}] Created LOI content from {len(found_fields)} found fields")
        
        # Use the enhanced orchestration system with clause library integration
        logger.info(f"[{session_id}] Using enhanced orchestration with clause library and data mapping")
        
        # Prepare output directory
        output_dir = Path("generated_spas") / session_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        spa_file_md = output_dir / f"SPA_{session_id}.md"
        spa_file_txt = output_dir / f"SPA_{session_id}.txt"
        
        # Create sections directory for individual section files
        sections_dir = output_dir / "sections"
        sections_dir.mkdir(exist_ok=True)
        
        # Import the NEW section-by-section orchestration system
        from graph_builder import run_section_by_section_spa_orchestration
        
        # Run SECTION-BY-SECTION orchestration with optimized memory usage
        logger.info(f"[{session_id}] 🚀 Starting SECTION-BY-SECTION orchestration with {len(found_fields)} extracted fields")
        logger.info(f"[{session_id}] 🎯 Processing mode: Load → Extract → Prompt → Generate → Save → Cleanup (per section)")
        
        orchestration_result = run_section_by_section_spa_orchestration(final_data, session_id, str(spa_file_md), str(sections_dir))
        
        logger.info(f"[{session_id}] ✅ Section-by-section orchestration completed")
        logger.info(f"[{session_id}] 📊 Status: {orchestration_result['status']}")
        logger.info(f"[{session_id}] 📈 Sections completed: {len(orchestration_result['completed_sections'])}/{orchestration_result['total_sections']}")
        
        if orchestration_result.get("errors"):
            logger.warning(f"[{session_id}] ⚠️ Orchestration completed with {len(orchestration_result['errors'])} warnings: {orchestration_result['errors']}")
        
        # Create text version from the section-by-section built markdown file
        # (The markdown file was already created by the section-by-section orchestration)
        with open(spa_file_md, "r", encoding="utf-8") as md_file:
            spa_content = md_file.read()
        
        with open(spa_file_txt, "w", encoding="utf-8") as txt_file:
            # Convert markdown to plain text
            plain_text = re.sub(r'[#*_`]', '', spa_content)
            txt_file.write(plain_text)
        
        # Save metadata (individual section files were already created by section-by-section orchestration)
        # Calculate orchestration statistics from section-by-section results
        total_clauses_generated = sum(
            section_info.get("clauses_generated", 0) 
            for section_info in orchestration_result.get("section_results", {}).values()
        )
        
        metadata = {
            "session_id": session_id,
            "generation_date": datetime.now().isoformat(),
            "orchestration_results": {
                "total_clauses": total_clauses_generated,
                "sections_completed": len(orchestration_result.get("completed_sections", [])),
                "total_sections": orchestration_result.get("total_sections", 16),
                "processing_mode": "section_by_section",
                "errors": orchestration_result.get("errors", [])
            },
            "validation_results": {
                "status": orchestration_result.get("status", "completed"),
                "section_results": orchestration_result.get("section_results", {})
            },
            "output_files": {
                "spa_markdown_path": str(spa_file_md),
                "spa_text_path": str(spa_file_txt)
            }
        }
        
        metadata_file = output_dir / f"metadata_{session_id}.json"
        with open(metadata_file, "w", encoding='utf-8') as mf:
            json.dump(metadata, mf, indent=2, ensure_ascii=False)
        
        # Update session with output files
        session = redis_service.get_spa_session(session_id)
        if session:
            session["output_files"].update({
                "spa_markdown_path": str(spa_file_md),
                "spa_text_path": str(spa_file_txt),
                "metadata_path": str(metadata_file)
            })
            
            # Update session status
            session["status"] = "completed"
            session["progress"] = 100
            session["current_step"] = "Incremental SPA generation completed successfully"
            session["completion_time"] = datetime.now().isoformat()
            
            # Save updated session to Redis
            redis_service.set_spa_session(session_id, session)
        
        logger.info(f"[{session_id}] ✅ Incremental SPA generation completed successfully")
        logger.info(f"[{session_id}] All extracted data has been populated in the SPA using clause library context")
        
    except Exception as e:
        logger.error(f"[{session_id}] ❌ Threaded SPA generation failed: {str(e)}")
        # Update session with error
        session = redis_service.get_spa_session(session_id)
        if session:
            session["status"] = "failed"
            session["error"] = str(e)
            session["current_step"] = f"Failed: {str(e)}"
            redis_service.set_spa_session(session_id, session)

@app.get("/api/spa-content/{session_id}")
async def get_spa_content(session_id: str):
    """
    📄 **Get SPA Content API**
    
    Returns the current content of the SPA markdown file, even if still under construction.
    Perfect for real-time viewing of generated content as sections are completed.
    
    **Features:**
    - ✅ Works during generation (shows partial content)
    - ✅ Returns full content when complete
    - ✅ Includes file metadata (size, last modified)
    - ✅ Error handling for missing files
    
    **Use Cases:**
    - 📖 Real-time document preview
    - 🔄 Progress monitoring with actual content
    - 📊 Content validation during generation
    """
    try:
        # Check if session directory exists
        session_dir = Path("generated_spas") / session_id
        spa_file_md = session_dir / f"SPA_{session_id}.md"
        
        if not session_dir.exists():
            raise HTTPException(
                status_code=404, 
                detail=f"Session directory not found for session_id: {session_id}"
            )
        
        if not spa_file_md.exists():
            # Check if generation has started by looking for session in Redis
            session = redis_service.get_spa_session(session_id)
            if session:
                status = session.get("status", "unknown")
                if status in ["processing", "generating"]:
                    return {
                        "session_id": session_id,
                        "status": "generation_in_progress",
                        "content": "",
                        "message": "SPA file not yet created. Generation in progress.",
                        "file_info": {
                            "exists": False,
                            "size_bytes": 0,
                            "last_modified": None
                        },
                        "generation_status": {
                            "current_step": session.get("current_step", "Starting"),
                            "progress": session.get("progress", 0),
                            "sections_completed": len(session.get("sections_completed", [])),
                            "total_sections": session.get("total_sections", 0)
                        }
                    }
            
            raise HTTPException(
                status_code=404, 
                detail=f"SPA file not found for session_id: {session_id}"
            )
        
        # Read the current content of the SPA file
        try:
            with open(spa_file_md, "r", encoding="utf-8") as file:
                content = file.read()
        except Exception as read_error:
            raise HTTPException(
                status_code=500,
                detail=f"Error reading SPA file: {str(read_error)}"
            )
        
        # Get file metadata
        file_stats = spa_file_md.stat()
        file_size = file_stats.st_size
        last_modified = datetime.fromtimestamp(file_stats.st_mtime).isoformat()
        
        # Get session info for additional context
        session = redis_service.get_spa_session(session_id)
        generation_status = {}
        if session:
            generation_status = {
                "status": session.get("status", "unknown"),
                "current_step": session.get("current_step", ""),
                "progress": session.get("progress", 0),
                "sections_completed": len(session.get("sections_completed", [])),
                "total_sections": session.get("total_sections", 0),
                "start_time": session.get("start_time"),
                "completion_time": session.get("completion_time")
            }
        
        # Calculate content statistics
        word_count = len(content.split()) if content else 0
        line_count = len(content.splitlines()) if content else 0
        char_count = len(content) if content else 0
        
        return {
            "session_id": session_id,
            "status": "success",
            "content": content,
            "file_info": {
                "exists": True,
                "size_bytes": file_size,
                "last_modified": last_modified,
                "file_path": str(spa_file_md)
            },
            "content_stats": {
                "word_count": word_count,
                "line_count": line_count,
                "character_count": char_count,
                "estimated_pages": round(word_count / 300, 2) if word_count > 0 else 0
            },
            "generation_status": generation_status,
            "message": "SPA content retrieved successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get SPA content for {session_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get SPA content: {str(e)}"
        )

@app.get("/api/spa-content-raw/{session_id}")
async def get_spa_content_raw(session_id: str):
    """
    📄 **Get SPA Raw Content API**
    
    Returns just the raw markdown content as plain text.
    Simpler version of /api/spa-content/ for direct text access.
    
    **Perfect for:**
    - 📖 Direct text display in frontend
    - 📋 Copy-paste operations  
    - 🔄 Simple content fetching
    """
    try:
        # Check if session directory exists
        session_dir = Path("generated_spas") / session_id
        spa_file_md = session_dir / f"SPA_{session_id}.md"
        
        if not session_dir.exists():
            raise HTTPException(
                status_code=404, 
                detail=f"Session directory not found for session_id: {session_id}"
            )
        
        if not spa_file_md.exists():
            # Check if generation is in progress
            session = redis_service.get_spa_session(session_id)
            if session and session.get("status") in ["processing", "generating"]:
                return {
                    "content": "",
                    "message": "Generation in progress. File not yet created."
                }
            
            raise HTTPException(
                status_code=404, 
                detail=f"SPA file not found for session_id: {session_id}"
            )
        
        # Read and return the content
        try:
            with open(spa_file_md, "r", encoding="utf-8") as file:
                content = file.read()
            
            return {
                "content": content
            }
            
        except Exception as read_error:
            raise HTTPException(
                status_code=500,
                detail=f"Error reading SPA file: {str(read_error)}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get raw SPA content for {session_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to get raw SPA content: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 