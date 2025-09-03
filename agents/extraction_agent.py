import sys, os
from agents.base_agent import BaseAgent, AgentState, AgentType
from config import config
from services.llm_service import LLMService
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import fitz  # PyMuPDF
import docx
import json
from langchain_core.agents import AgentAction, AgentFinish
from langchain.agents import AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
import hashlib
from difflib import SequenceMatcher
import pytesseract
from pdf2image import convert_from_bytes
import cv2
import numpy as np
import logging
# from services.redis_service import RedisService
import os
import spacy
from langdetect import detect
# Load spaCy model globally
try:
    nlp = spacy.load('en_core_web_sm')
except Exception:
    nlp = None

class ExtractedContent(BaseModel):
    """Model for extracted document content"""
    text: str
    structure: Dict[str, Any]
    language: str
    confidence_scores: Dict[str, float]
    page_checksums: List[str]
    layout_info: Dict[str, Any]
    extraction_method: str = Field(default="pymupdf")  # Add separate field for extraction method
    entities: List[Dict[str, Any]] = Field(default_factory=list)  # New field for NER results
    sections: List[Dict[str, Any]] = Field(default_factory=list)  # New: detected sections
    document_type: Dict[str, Any] = Field(default_factory=dict)  # New: doc type + confidence
    metrics: Dict[str, Any] = Field(default_factory=dict)  # New: content metrics
    chunks: List[Dict[str, Any]] = Field(default_factory=list)  # New: annotated chunks
    structured_fields: Dict[str, Any] = Field(default_factory=dict)  # SPA-ready fields
    
    # Enhanced legal entity extraction fields
    legal_entities: Dict[str, Any] = Field(default_factory=dict)  # Parties, addresses, etc.
    financial_terms: Dict[str, Any] = Field(default_factory=dict)  # Price, consideration, caps, etc.
    temporal_entities: Dict[str, Any] = Field(default_factory=dict)  # Dates, periods, deadlines
    legal_references: Dict[str, Any] = Field(default_factory=dict)  # Cross-references, defined terms
    compliance_entities: Dict[str, Any] = Field(default_factory=dict)  # Regulatory, approvals, etc.
    risk_entities: Dict[str, Any] = Field(default_factory=dict)  # Warranties, indemnities, etc.
    document_structure: Dict[str, Any] = Field(default_factory=dict)  # Sections, clauses, hierarchy
    
    # File metadata
    filename: str = Field(default="")  # Original filename
    file_path: str = Field(default="")  # Full file path
    file_size: int = Field(default=0)  # File size in bytes
    processing_timestamp: str = Field(default="")  # When the file was processed

# Remove inheritance from AgentState and redefine as a Pydantic model
class ExtractionState(BaseModel):
    input_data: Dict[str, Any] = Field(default_factory=dict)
    output_data: Dict[str, Any] = Field(default_factory=dict)
    context: Dict[str, Any] = Field(default_factory=dict)
    extracted_contents: List[ExtractedContent] = Field(default_factory=list)
    extraction_metrics: Dict[str, Any] = Field(default_factory=dict)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    error: str = ""

class ExtractionAgent(BaseAgent):
    def __init__(self):
        super().__init__(AgentType.INTAKE, "extraction_agent")
        
        # Initialize logging
        self.logger = logging.getLogger(self.agent_name)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Initialize LLM and agent
        self.llm = ChatOpenAI(temperature=0)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are an expert legal document extraction agent. "
             "Your job is to extract content with 100% accuracy, preserving all structure, formatting, and relationships. "
             "Do NOT hallucinate or invent any data. "
             "If a field is missing or not present in the document, leave it blank or mark as 'NOT FOUND'. "
             "Be extremely careful to only extract what is explicitly present in the document. "
             "If you are unsure, do not guess. "
             "Always return the extracted data in the correct structure, and never add information that is not in the document."
            ),
            ("user", "{input}")
        ])
        
        self.agent_executor = AgentExecutor(
            agent=self.prompt,
            tools=[],  # Custom tools can be added here
            verbose=True
        )
        
        # Initialize OCR (make it optional)
        try:
            pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_PATH
            self.ocr_available = True
        except:
            self.logger.warning("Tesseract OCR not available - will use PyMuPDF only")
            self.ocr_available = False
        # self.redis_service = RedisService()
        self.llm_service = LLMService()
    
    def calculate_page_checksum(self, page_content: str) -> str:
        """Calculate checksum for a page's content"""
        return hashlib.sha256(page_content.encode()).hexdigest()
    
    def extract_with_pymupdf(self, content: bytes) -> Dict[str, Any]:
        """Extract content using PyMuPDF"""
        doc = fitz.open(stream=content, filetype="pdf")
        text_content = []
        structure = {"pages": []}
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Extract text with formatting
            text = page.get_text("dict")
            text_content.append(text)
            
            # Extract layout information
            blocks = page.get_text("blocks")
            tables = page.find_tables()
            images = page.get_images()
            
            # Store page structure
            structure["pages"].append({
                "page_number": page_num + 1,
                "blocks": blocks,
                "tables": [table.bbox for table in tables],
                "images": images
            })
        
        return {
            "text": text_content,
            "structure": structure
        }
    
    def extract_with_tesseract(self, content: bytes) -> Dict[str, Any]:
        """Extract content using Tesseract OCR"""
        # Convert PDF to images
        images = convert_from_bytes(content)
        text_content = []
        structure = {"pages": []}
        
        for i, image in enumerate(images):
            # Convert to OpenCV format
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Image preprocessing
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # OCR with detailed output
            ocr_data = pytesseract.image_to_data(denoised, output_type=pytesseract.Output.DICT)
            
            # Extract text and confidence scores
            page_text = []
            confidences = []
            blocks = []
            
            for j in range(len(ocr_data["text"])):
                if int(ocr_data["conf"][j]) > -1:  # Filter out low confidence
                    text = ocr_data["text"][j]
                    conf = float(ocr_data["conf"][j])
                    
                    if text.strip():
                        page_text.append(text)
                        confidences.append(conf)
                        
                        # Store block information
                        blocks.append({
                            "text": text,
                            "confidence": conf,
                            "bbox": (
                                ocr_data["left"][j],
                                ocr_data["top"][j],
                                ocr_data["left"][j] + ocr_data["width"][j],
                                ocr_data["top"][j] + ocr_data["height"][j]
                            )
                        })
            
            text_content.append(" ".join(page_text))
            structure["pages"].append({
                "page_number": i + 1,
                "blocks": blocks,
                "average_confidence": sum(confidences) / len(confidences) if confidences else 0
            })
        
        return {
            "text": text_content,
            "structure": structure
        }
    
    def compare_extractions(self, extraction1: Dict[str, Any], extraction2: Dict[str, Any]) -> float:
        """Compare two extractions and return similarity score"""
        text1 = " ".join(extraction1["text"])
        text2 = " ".join(extraction2["text"])
        
        return SequenceMatcher(None, text1, text2).ratio()
    
    def extract_entities_and_language(self, text: str) -> dict:
        """Extract entities and detect language from text using spaCy and langdetect."""
        entities = []
        if nlp:
            doc = nlp(text)
            for ent in doc.ents:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "start_char": ent.start_char,
                    "end_char": ent.end_char
                })
        try:
            language = detect(text)
        except Exception:
            language = "unknown"
        return {"entities": entities, "language": language}

    async def detect_sections_with_llm(self, text: str) -> List[Dict[str, Any]]:
        """Use LLM to identify and label all major sections/clauses in the document."""
        prompt = (
            "You are a legal document analysis expert. List all major sections and clauses in the following document. "
            "For each section, return a JSON object with: 'title', 'start_char', 'end_char', and a short 'summary'. "
            "Do not use regex. Use your understanding of legal structure.\n\nDocument:\n" + text[:12000]
        )
        llm_response = await self.llm_service.analyze_document(text, analysis_type="section_detection")
        # Expecting llm_response["sections"] as a list of dicts
        return llm_response.get("sections", [])

    async def classify_document_type_with_llm(self, text: str) -> Dict[str, Any]:
        """Use LLM to classify the document type and return a confidence score."""
        prompt = (
            "You are a legal document classifier. What type of legal document is this (e.g., SPA, NDA, Term Sheet, etc.)? "
            "Return a JSON object with 'type' and 'confidence' (0.0-1.0).\n\nDocument:\n" + text[:12000]
        )
        llm_response = await self.llm_service.analyze_document(text, analysis_type="document_type_classification")
        # Expecting llm_response["document_type"] as a dict
        return llm_response.get("document_type", {})

    def compute_content_metrics(self, text: str) -> dict:
        """Compute word count, estimated pages, etc."""
        word_count = len(text.split())
        estimated_pages = max(1, text.count('\n\n') // 40)  # crude: 40 paras per page
        return {
            "word_count": word_count,
            "estimated_pages": estimated_pages
        }

    def annotate_chunks(self, text: str, sections: List[Dict[str, Any]], entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """For each section, annotate with entities, financial terms, and dates found within that section."""
        chunks = []
        for section in sections:
            start = section.get("start_char", 0)
            end = section.get("end_char", 0)
            section_text = text[start:end]
            # Entities in this section
            section_entities = [e for e in entities if e["start_char"] >= start and e["end_char"] <= end]
            # Financial terms and dates (from NER labels)
            financial_terms = [e for e in section_entities if e["label"] in ("MONEY", "PERCENT", "CARDINAL")]
            dates = [e for e in section_entities if e["label"] == "DATE"]
            chunks.append({
                "title": section.get("title", ""),
                "start_char": start,
                "end_char": end,
                "text": section_text,
                "entities": section_entities,
                "financial_terms": financial_terms,
                "dates": dates
            })
        return chunks

    async def build_semantic_chunks(self, combined_text: str) -> List[Dict[str, Any]]:
        """Build semantic chunks using LLM sectioning with safe fallbacks."""
        section_result = await self.llm_service.extract_semantic_sections(combined_text)
        sections = section_result.get("sections", []) if isinstance(section_result, dict) else []
        if not sections:
            # Fallback: single chunk for entire text
            return [{"title": "Document", "start_char": 0, "end_char": len(combined_text), "text": combined_text}]
        chunks = []
        for s in sections:
            start = max(0, int(s.get("start_char", 0) or 0))
            end = max(start, int(s.get("end_char", start)) or start)
            chunks.append({
                "title": s.get("title") or "Section",
                "level": s.get("level", 1),
                "start_char": start,
                "end_char": end,
                "text": combined_text[start:end]
            })
        return chunks

    async def process(self, state: ExtractionState) -> ExtractionState:
        """Process documents through extraction pipeline"""
        try:
            session_id = state.input_data.get("session_id")
            for doc in state.input_data.get("documents", []):
                content = doc["content"]
                metadata = doc["metadata"]
                
                # Capture file metadata
                import datetime
                import os
                from pathlib import Path
                
                # Extract filename from metadata or generate one
                filename = metadata.get("filename", "unknown_document")
                file_path = metadata.get("file_path", "")
                file_size = len(content)  # Size in bytes
                processing_timestamp = datetime.datetime.now().isoformat()
                
                # Try simple PyMuPDF extraction first
                extraction_method_used = "pymupdf"
                try:
                    pymupdf_extraction = self.extract_with_pymupdf(content)
                    final_extraction = pymupdf_extraction
                    confidence = 0.9  # High confidence for clean extraction
                    
                    # Only try OCR if PyMuPDF extraction seems incomplete
                    # Check if we have actual text content from the structured extraction
                    extracted_text_length = 0
                    total_pages = len(pymupdf_extraction["text"])
                    
                    self.logger.debug(f"Checking PyMuPDF extraction quality for {total_pages} pages")
                    
                    for page_idx, page_data in enumerate(pymupdf_extraction["text"]):
                        page_text_length = 0
                        if isinstance(page_data, dict):
                            # Extract text from PyMuPDF's structured format (dict format)
                            for block in page_data.get("blocks", []):
                                if block.get("type") == 0:  # Text block
                                    for line in block.get("lines", []):
                                        for span in line.get("spans", []):
                                            span_text = span.get("text", "")
                                            page_text_length += len(span_text)
                        elif isinstance(page_data, str):
                            page_text_length = len(page_data)
                        
                        extracted_text_length += page_text_length
                        self.logger.debug(f"Page {page_idx + 1}: {page_text_length} characters")
                    
                    self.logger.info(f"PyMuPDF extracted {extracted_text_length} total characters from {total_pages} pages")
                    
                    # Use a more reasonable threshold - require at least 50 characters per page on average
                    min_expected_chars = max(100, total_pages * 50)
                    
                    if extracted_text_length < min_expected_chars:
                        self.logger.warning(f"PyMuPDF extraction insufficient ({extracted_text_length} < {min_expected_chars} chars), attempting OCR fallback")
                        if self.ocr_available:
                            try:
                                tesseract_extraction = self.extract_with_tesseract(content)
                                extraction_method_used = "ocr"
                                # Compare extractions
                                similarity_score = self.compare_extractions(
                                    pymupdf_extraction,
                                    tesseract_extraction
                                )
                                
                                if len(tesseract_extraction["text"]) > len(pymupdf_extraction["text"]):
                                    final_extraction = tesseract_extraction
                                    confidence = 0.7  # Lower confidence for OCR
                                else:
                                    final_extraction = self.merge_extractions(
                                        pymupdf_extraction,
                                        tesseract_extraction
                                    )
                                    extraction_method_used = "hybrid"
                                    confidence = (0.9 + 0.7) / 2
                                    
                            except Exception as ocr_error:
                                self.logger.warning(f"OCR extraction failed: {ocr_error}")
                                # Fall back to PyMuPDF only
                                final_extraction = pymupdf_extraction
                                extraction_method_used = "pymupdf_fallback"
                                confidence = 0.8
                        else:
                            self.logger.info("OCR not available, using PyMuPDF extraction only")
                            final_extraction = pymupdf_extraction
                            extraction_method_used = "pymupdf_only"
                            confidence = 0.8
                    
                except Exception as pdf_error:
                    self.logger.error(f"PDF extraction failed: {pdf_error}")
                    extraction_method_used = "fallback"
                    # Create a minimal extraction from raw bytes if possible
                    try:
                        # Try to extract any readable text
                        text_content = content.decode('utf-8', errors='ignore')
                        final_extraction = {
                            "text": [text_content],
                            "structure": {"pages": [{"page_number": 1, "blocks": []}]}
                        }
                        confidence = 0.3
                    except:
                        # Last resort - empty extraction
                        final_extraction = {
                            "text": [""],
                            "structure": {"pages": []}
                        }
                        confidence = 0.0
                
                # Calculate page checksums safely
                page_checksums = []
                for page in final_extraction["text"]:
                    if isinstance(page, str):
                        page_checksums.append(self.calculate_page_checksum(page))
                    else:
                        page_checksums.append(self.calculate_page_checksum(str(page)))
                
                # Create ExtractedContent
                text_content = final_extraction["text"]
                if isinstance(text_content, list):
                    # Convert structured text to plain text
                    plain_text_pages = []
                    for page_data in text_content:
                        if isinstance(page_data, dict):
                            # Extract text from PyMuPDF's structured format
                            page_text = ""
                            for block in page_data.get("blocks", []):
                                if block.get("type") == 0:  # Text block
                                    block_text = ""
                                    for line in block.get("lines", []):
                                        line_text = ""
                                        for span in line.get("spans", []):
                                            span_text = span.get("text", "")
                                            line_text += span_text
                                        if line_text.strip():  # Only add non-empty lines
                                            block_text += line_text.rstrip() + "\n"
                                    if block_text.strip():  # Only add non-empty blocks
                                        page_text += block_text + "\n"  # Add spacing between blocks
                            plain_text_pages.append(page_text.strip())
                        elif isinstance(page_data, str):
                            plain_text_pages.append(page_data)
                        else:
                            plain_text_pages.append(str(page_data))
                    combined_text = "\n\n".join(filter(None, plain_text_pages))  # Filter out empty pages
                    # Build page start offsets for provenance mapping
                    page_start_offsets = []
                    running = 0
                    for i, ptxt in enumerate(plain_text_pages):
                        page_start_offsets.append(running)
                        running += len(ptxt) + (2 if i < len(plain_text_pages) - 1 else 0)  # account for "\n\n"
                else:
                    combined_text = str(text_content)
                    page_start_offsets = [0]
                
                # Calculate average page confidence
                page_confidences = []
                for page_data in final_extraction["structure"].get("pages", []):
                    if "average_confidence" in page_data:
                        page_confidences.append(page_data["average_confidence"])
                    else:
                        page_confidences.append(confidence)
                
                avg_page_confidence = sum(page_confidences) / len(page_confidences) if page_confidences else confidence
                
                entity_lang = self.extract_entities_and_language(combined_text)
                sections = await self.detect_sections_with_llm(combined_text)
                # Classify document with dedicated classifier and fall back to LLM section-based guess
                doc_cls = await self.llm_service.classify_document(combined_text)
                document_type = {"type": doc_cls.get("document_type", "unknown"), "confidence": doc_cls.get("confidence", 0.0)}
                metrics = self.compute_content_metrics(combined_text)
                emergent_metadata = {}
                coverage = {}
                mined_facts = []
                chunks = []
                if config.SINGLE_PASS_EXTRACTION:
                    ultra = await self.llm_service.single_pass_ultra_extraction(combined_text, document_type=document_type.get("type", "unknown"))
                    # Wire outputs
                    sections = ultra.get("sections", sections)
                    mined_facts = ultra.get("facts", [])
                    emergent_metadata = ultra.get("metadata", {})
                    coverage = {"single_pass": True}
                    llm_structured = {"extracted_info": ultra.get("structured_fields", {})}
                    cap_rows = ultra.get("cap_table", {}).get("rows", [])
                else:
                    # Build semantic chunks, then mine facts per chunk (parallel)
                    semantic_chunks = await self.build_semantic_chunks(combined_text)
                    import asyncio
                    async def process_chunk(ch):
                        facts = await self.llm_service.extract_chunk_facts(ch["text"], document_type=document_type.get("type", "unknown"))
                        out = []
                        for f in facts.get("facts", []):
                            f["section_title"] = ch.get("title")
                            ev = (f.get("evidence") or "").strip()
                            if ev:
                                try:
                                    idx = combined_text.find(ev)
                                    if idx >= 0 and page_start_offsets:
                                        page_num = 1
                                        for pi, start in enumerate(page_start_offsets):
                                            if start <= idx:
                                                page_num = pi + 1
                                            else:
                                                break
                                        f["page"] = page_num
                                except Exception:
                                    pass
                            out.append(f)
                        if config.ENABLE_SENTENCE_LABELS:
                            sent_labels = await self.llm_service.classify_sentences(ch["text"]) or {}
                            ch["sentence_labels"] = sent_labels.get("sentences", [])
                        return out
                    mined_lists = await asyncio.gather(*[process_chunk(ch) for ch in semantic_chunks])
                    mined_facts = [f for sub in mined_lists for f in sub]
                    chunks = self.annotate_chunks(combined_text, sections, entity_lang["entities"]) or []
                    aggregated = await self.llm_service.aggregate_facts(mined_facts, document_type=document_type.get("type", "unknown"))
                    emergent_metadata = aggregated.get("metadata", {})
                    coverage = aggregated.get("coverage", {})
                    # Cap table extraction (LLM-assisted)
                    cap = await self.llm_service.extract_cap_table(combined_text)
                if 'cap' in locals() and isinstance(cap, dict):
                    cap_rows = cap.get("rows", [])
                # Ensure rows iterable
                if not isinstance(cap_rows, list):
                    cap_rows = []
                cap_typed = []
                total_shares = 0
                total_pct = 0.0
                for r in cap_rows or []:
                    if not isinstance(r, dict):
                        continue
                    name_val = r.get("shareholder")
                    name = name_val.strip() if isinstance(name_val, str) else str(name_val) if name_val is not None else ""
                    shares_val = r.get("shares")
                    pct_val = r.get("ownership_pct")
                    # normalize shares
                    shares = None
                    if isinstance(shares_val, (int, float)):
                        try:
                            shares = int(shares_val)
                        except Exception:
                            shares = None
                    elif isinstance(shares_val, str):
                        try:
                            shares_str = shares_val.replace(",", "").strip()
                            shares = int(float(shares_str)) if shares_str else None
                        except Exception:
                            shares = None
                    # normalize pct
                    pct = None
                    if isinstance(pct_val, (int, float)):
                        try:
                            pct = float(pct_val)
                        except Exception:
                            pct = None
                    elif isinstance(pct_val, str):
                        try:
                            pct_str = pct_val.replace("%", "").strip()
                            pct = float(pct_str) if pct_str else None
                        except Exception:
                            pct = None
                    if shares is not None:
                        total_shares += shares
                    if pct is not None:
                        total_pct += pct
                    cap_typed.append({
                        "shareholder": name,
                        "shares": shares,
                        "ownership_pct": pct,
                        "evidence": r.get("evidence")
                    })
                cap_validation = {
                    "sum_pct": round(total_pct, 2),
                    "sum_pct_ok": abs(total_pct - 100.0) < 0.5 if total_pct else False,
                    "sum_shares": total_shares,
                    "row_count": len(cap_typed)
                }
                if isinstance(emergent_metadata, dict):
                    emergent_metadata.setdefault("cap_table", {})
                    emergent_metadata["cap_table"].update({"rows": cap_typed, "validation": cap_validation})
                # Attach mined facts sample and coverage for quick inspection
                if chunks:
                    chunks[0]["mined_facts_sample"] = mined_facts[:50]
                    chunks[0]["coverage"] = coverage
                
                # --- Dynamic, discovery-first metadata (no hardcoded entity lists) ---
                # Use emergent_metadata (aggregated facts) instead of fixed prompts
                parties_from_facts = (emergent_metadata.get("entities", {}) if isinstance(emergent_metadata, dict) else {}).get("people", [])
                companies_from_facts = (emergent_metadata.get("entities", {}) if isinstance(emergent_metadata, dict) else {}).get("companies", [])
                addresses_from_facts = (emergent_metadata.get("entities", {}) if isinstance(emergent_metadata, dict) else {}).get("addresses", [])
                economics_from_facts = emergent_metadata.get("economics", {}) if isinstance(emergent_metadata, dict) else {}
                timelines_from_facts = emergent_metadata.get("timelines", []) if isinstance(emergent_metadata, dict) else []
                references_from_facts = emergent_metadata.get("references", []) if isinstance(emergent_metadata, dict) else []
                
                # --- LLM SPA-ready structured extraction ---
                # Route schema based on document type
                schema_doc_type = document_type.get('type', 'unknown')
                llm_structured = await self.llm_service.extract_document_information(
                    combined_text,
                    document_type=schema_doc_type
                )
                # ---
                
                # Consolidate: discovered_fields = mined_facts, structured_fields from llm_structured
                extracted_content = ExtractedContent(
                    text=combined_text,
                    structure=final_extraction["structure"],
                    language=entity_lang["language"],
                    confidence_scores={
                        "overall": confidence,
                        "average_page": avg_page_confidence,
                        "text_quality": confidence * 0.9,  # Estimate text quality
                        "structure_quality": confidence * 0.8  # Estimate structure quality
                    },
                    page_checksums=page_checksums,
                    layout_info=final_extraction["structure"],
                    extraction_method=extraction_method_used,
                    entities=entity_lang["entities"], # Add this field to ExtractedContent
                    sections=sections,
                    document_type=document_type,
                    metrics={**metrics, "emergent_metadata_present": bool(emergent_metadata), "cap_table_rows": len(cap_typed), "cap_pct_sum": cap_validation.get("sum_pct")},
                    chunks=chunks,
                    structured_fields=llm_structured.get("extracted_info", {}),
                    
                    # Enhanced legal entity extraction fields
                    legal_entities={
                        "parties": parties_from_facts,
                        "addresses": addresses_from_facts,
                        "companies": companies_from_facts
                    },
                    financial_terms={
                        "extracted_data": economics_from_facts
                    },
                    temporal_entities={
                        "extracted_data": {"timelines": timelines_from_facts}
                    },
                    legal_references={
                        "extracted_data": {"references": references_from_facts,
                                           "defined_terms": emergent_metadata.get("defined_terms", []) if isinstance(emergent_metadata, dict) else []}
                    },
                    compliance_entities={
                        "extracted_data": emergent_metadata.get("conditions_precedent", {}) if isinstance(emergent_metadata, dict) else {}
                    },
                    risk_entities={
                        "extracted_data": emergent_metadata.get("risks", []) if isinstance(emergent_metadata, dict) else []
                    },
                    document_structure={
                        "structure_analysis": {"sections": sections}
                    },
                    
                    # File metadata
                    filename=filename,
                    file_path=file_path,
                    file_size=file_size,
                    processing_timestamp=processing_timestamp
                )
                
                state.extracted_contents.append(extracted_content)
                # Also expose discovered fields at state level for downstream consumers
                state.output_data.setdefault("discovered_fields", []).extend(mined_facts)
                state.output_data["emergent_metadata"] = emergent_metadata
                state.output_data["sections"] = sections
                
                # Store in Redis if session_id is available
                if session_id:
                    # self.redis_service.store_document(session_id, extracted_content.dict())
                    # Skip embedding generation for now to avoid OpenAI quota issues
                    # TODO: Implement embedding generation using AWS Bedrock
                    self.logger.info(f"Stored extracted content for session {session_id} (embedding skipped)")
                
                # Update metrics
                state.extraction_metrics[metadata["filename"]] = {
                    "confidence": confidence,
                    "page_count": len(page_checksums),
                    "extraction_method": extraction_method_used
                }
            
            # Update state output_data
            state.output_data = {
                "extracted_contents": state.extracted_contents,
                "total_documents": len(state.extracted_contents),
                "average_confidence": sum(
                    m["confidence"] for m in state.extraction_metrics.values()
                ) / len(state.extraction_metrics) if state.extraction_metrics else 0,
                "extraction_summary": state.extraction_metrics
            }
            
            # Update state metrics
            state.metrics.update({
                "total_documents": len(state.extracted_contents),
                "average_confidence": state.output_data["average_confidence"]
            })
            
        except Exception as e:
            self.logger.error(f"Extraction processing failed: {e}")
            state.error = str(e)
            
            # Create fallback output
            state.output_data = {
                "extracted_contents": [],
                "total_documents": 0,
                "average_confidence": 0.0,
                "extraction_summary": {},
                "error": str(e)
            }
            raise
            
        return state
    
    def merge_extractions(self, ext1: Dict[str, Any], ext2: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two extractions intelligently"""
        merged_text = []
        merged_structure = {"pages": []}
        
        for i in range(len(ext1["text"])):
            # Compare page texts
            text1 = ext1["text"][i]
            text2 = ext2["text"][i]
            
            # Use the longer text as it likely contains more information
            merged_text.append(text1 if len(text1) > len(text2) else text2)
            
            # Merge page structure
            merged_structure["pages"].append({
                "page_number": i + 1,
                "blocks": ext1["structure"]["pages"][i]["blocks"],  # Use PyMuPDF blocks
                "tables": ext1["structure"]["pages"][i].get("tables", []),
                "images": ext1["structure"]["pages"][i].get("images", []),
                "ocr_blocks": ext2["structure"]["pages"][i]["blocks"]  # Keep OCR blocks
            })
        
        return {
            "text": merged_text,
            "structure": merged_structure
        }
    
    def validate_input(self, state: ExtractionState) -> bool:
        """Validate extraction input"""
        if not isinstance(state, ExtractionState):
            raise ValueError("Invalid state type")
        
        if not state.input_data.get("documents"):
            raise ValueError("No documents provided for extraction")
            
        return True
    
    def validate_output(self, state: ExtractionState) -> bool:
        """Validate extraction output"""
        if not state.extracted_contents:
            raise ValueError("No content extracted")
            
        # Validate extraction quality
        for content in state.extracted_contents:
            if content.confidence_scores["overall"] < config.MIN_EXTRACTION_CONFIDENCE:
                raise ValueError(f"Extraction confidence too low: {content.confidence_scores['overall']}")
        
        return True 


    def extract_entities_with_reasoning(self, text: str, entity_type: str) -> List[Dict[str, Any]]:
        """Extract specific entity types with reasoning using spaCy and custom logic"""
        entities = []
        
        if not nlp:
            return entities
            
        doc = nlp(text)
        
        # Define entity patterns based on type
        if entity_type == "PARTIES":
            # Look for organization names, person names
            for ent in doc.ents:
                if ent.label_ in ["ORG", "PERSON"]:
                    entities.append({
                        "text": ent.text,
                        "type": "PARTY",
                        "label": ent.label_,
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "reasoning": f"Identified as {ent.label_} entity"
                    })
                    
        elif entity_type == "FINANCIAL":
            # Look for money, percentages, numbers
            for ent in doc.ents:
                if ent.label_ in ["MONEY", "PERCENT", "CARDINAL"]:
                    entities.append({
                        "text": ent.text,
                        "type": "FINANCIAL",
                        "label": ent.label_,
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "reasoning": f"Financial term: {ent.label_}"
                    })
                    
        elif entity_type == "DATES":
            # Look for dates and time periods
            for ent in doc.ents:
                if ent.label_ == "DATE":
                    entities.append({
                        "text": ent.text,
                        "type": "DATE",
                        "label": ent.label_,
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "reasoning": "Date/time reference"
                    })
                    
        elif entity_type == "ADDRESSES":
            # Look for location entities
            for ent in doc.ents:
                if ent.label_ == "GPE" or ent.label_ == "LOC":
                    entities.append({
                        "text": ent.text,
                        "type": "ADDRESS",
                        "label": ent.label_,
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "reasoning": f"Location reference: {ent.label_}"
                    })
        
        return entities

    def execute_core(self, *args, **kwargs):
        """Required by BaseAgent. Not used directly in ExtractionAgent."""
        pass 