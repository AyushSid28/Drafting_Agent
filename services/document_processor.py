import os
import logging
from typing import Optional, Dict, Any
import asyncio
from pathlib import Path

# Document processing libraries
try:
    import fitz  # PyMuPDF - richer PDF support
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    import PyPDF2
    from docx import Document
    PDF_AVAILABLE = True
    DOCX_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    DOCX_AVAILABLE = False

from agents.extraction_agent import ExtractionAgent, ExtractionState
# from models import UploadedDocument  # Commented out for now

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Service for processing uploaded documents and extracting text content"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        
    async def extract_text(self, file_path: str) -> str:
        """Extract text from uploaded document"""
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            raise ValueError(f"File size ({file_size} bytes) exceeds maximum allowed size ({self.max_file_size} bytes)")
            
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
            
        try:
            if file_extension == '.pdf':
                return await self._extract_from_pdf(file_path)
            elif file_extension in ['.docx', '.doc']:
                return await self._extract_from_docx(file_path)
            elif file_extension == '.txt':
                return await self._extract_from_txt(file_path)
            else:
                raise ValueError(f"Handler not implemented for {file_extension}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise
            
    async def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file using PyMuPDF if available, else PyPDF2"""
        if PYMUPDF_AVAILABLE:
            try:
                text_content = []
                with fitz.open(file_path) as doc:
                    for page_num in range(len(doc)):
                        page = doc[page_num]
                        text_dict = page.get_text("dict")
                        page_text = self._extract_text_from_dict(text_dict)
                        if page_text.strip():
                            text_content.append(page_text)
                combined_text = "\n\n".join(text_content)
                logger.info(f"PyMuPDF extracted {len(combined_text)} total characters from {len(text_content)} pages")
                return combined_text
            except Exception as e:
                logger.warning(f"PyMuPDF extraction failed, falling back to PyPDF2: {e}")
        if PDF_AVAILABLE:
            try:
                text = ""
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text += page.extract_text() + "\n"
                return text.strip()
            except Exception as e:
                logger.error(f"Error processing PDF: {str(e)}")
                raise RuntimeError(f"Failed to extract text from PDF: {str(e)}")
        raise RuntimeError("No PDF processing library available. Please install PyMuPDF or PyPDF2.")

    def _extract_text_from_dict(self, text_dict: dict) -> str:
        """Extract text from PyMuPDF's structured text dictionary"""
        page_text = ""
        for block in text_dict.get("blocks", []):
            if block.get("type") == 0:  # Text block
                block_text = ""
                for line in block.get("lines", []):
                    line_text = ""
                    for span in line.get("spans", []):
                        span_text = span.get("text", "")
                        line_text += span_text
                    if line_text.strip():
                        block_text += line_text.rstrip() + "\n"
                if block_text.strip():
                    page_text += block_text + "\n"
        return page_text.strip()
            
    async def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        
        if not DOCX_AVAILABLE:
            raise RuntimeError("python-docx library not available. Please install it to process DOCX files.")
            
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
                
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error processing DOCX: {str(e)}")
            raise RuntimeError(f"Failed to extract text from DOCX: {str(e)}")
            
    async def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                
            return text.strip()
            
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    text = file.read()
                return text.strip()
            except Exception as e:
                logger.error(f"Error processing TXT with latin-1 encoding: {str(e)}")
                raise RuntimeError(f"Failed to extract text from TXT: {str(e)}")
                
        except Exception as e:
            logger.error(f"Error processing TXT: {str(e)}")
            raise RuntimeError(f"Failed to extract text from TXT: {str(e)}")
            
    def get_document_metadata(self, file_path: str) -> Dict[str, Any]:
        """Get metadata about the document, using PyMuPDF if available for PDFs"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        file_stats = os.stat(file_path)
        file_extension = Path(file_path).suffix.lower()
        metadata = {
            "file_size": file_stats.st_size,
            "file_extension": file_extension,
            "created_time": file_stats.st_ctime,
            "modified_time": file_stats.st_mtime,
            "is_supported": file_extension in self.supported_formats
        }
        # Add format-specific metadata
        if file_extension == '.pdf':
            if PYMUPDF_AVAILABLE:
                try:
                    with fitz.open(file_path) as doc:
                        metadata.update({
                            "page_count": len(doc),
                            "has_metadata": bool(doc.metadata),
                            "is_encrypted": doc.needs_pass,
                            "extraction_method": "pymupdf"
                        })
                except Exception:
                    pass
            elif PDF_AVAILABLE:
                try:
                    with open(file_path, 'rb') as file:
                        pdf_reader = PyPDF2.PdfReader(file)
                        metadata.update({
                            "page_count": len(pdf_reader.pages),
                            "has_metadata": bool(pdf_reader.metadata),
                            "is_encrypted": pdf_reader.is_encrypted,
                            "extraction_method": "pypdf2"
                        })
                except Exception:
                    pass
        elif file_extension in ['.docx', '.doc'] and DOCX_AVAILABLE:
            try:
                doc = Document(file_path)
                metadata.update({
                    "paragraph_count": len(doc.paragraphs),
                    "has_tables": len(doc.tables) > 0,
                    "table_count": len(doc.tables),
                    "extraction_method": "python-docx"
                })
            except Exception:
                pass
        return metadata
        
    def validate_document(self, file_path: str) -> Dict[str, Any]:
        """Validate uploaded document"""
        
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Check if file exists
        if not os.path.exists(file_path):
            validation_result["is_valid"] = False
            validation_result["errors"].append("File does not exist")
            return validation_result
            
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            validation_result["is_valid"] = False
            validation_result["errors"].append(f"File size ({file_size} bytes) exceeds maximum allowed size ({self.max_file_size} bytes)")
            
        # Check file extension
        file_extension = Path(file_path).suffix.lower()
        if file_extension not in self.supported_formats:
            validation_result["is_valid"] = False
            validation_result["errors"].append(f"Unsupported file format: {file_extension}")
            
        # Check if file is empty
        if file_size == 0:
            validation_result["is_valid"] = False
            validation_result["errors"].append("File is empty")
            
        # Check if required libraries are available
        if file_extension == '.pdf' and not PYMUPDF_AVAILABLE and not PDF_AVAILABLE:
            validation_result["is_valid"] = False
            validation_result["errors"].append("PDF processing not available. Please install PyMuPDF or PyPDF2.")
            
        if file_extension in ['.docx', '.doc'] and not DOCX_AVAILABLE:
            validation_result["is_valid"] = False
            validation_result["errors"].append("DOCX processing not available. Please install python-docx.")
            
        return validation_result
        
    async def process_document(self, file_path: str, file_id: str, filename: str):  # Removed UploadedDocument return type
        """Process a document and return structured data"""
        
        # Validate document
        validation_result = self.validate_document(file_path)
        if not validation_result["is_valid"]:
            raise ValueError(f"Document validation failed: {', '.join(validation_result['errors'])}")
            
        # Extract text
        extracted_text = await self.extract_text(file_path)
        
        # Get metadata
        metadata = self.get_document_metadata(file_path)
        
        # Create document object
        document = UploadedDocument(
            file_id=file_id,
            filename=filename,
            extracted_text=extracted_text,
            file_path=file_path
        )
        
        return document
        
    def cleanup_file(self, file_path: str) -> bool:
        """Clean up temporary file"""
        
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {str(e)}")
            return False 