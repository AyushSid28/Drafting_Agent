from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from enum import Enum

class DocumentType(str, Enum):
    CONTRACT = "Contract"
    NDA = "NDA"
    SERVICE_AGREEMENT = "Service Agreement"
    SHARE_PURCHASE_AGREEMENT = "Share Purchase Agreement"
    EMPLOYMENT_AGREEMENT = "Employment Agreement"
    LEASE_AGREEMENT = "Lease Agreement"
    OTHER = "Other"

class AgentType(str, Enum):
    DRAFTING = "drafting"
    COMPLIANCE = "compliance"
    RESEARCH = "research"
    VALIDATION = "validation"
    RISK = "risk"

class AgentStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    PENDING = "pending"
    ERROR = "error"

# --- New Enums for SPA Generation APIs ---

class SectionStatus(str, Enum):
    """Status of a section in the SPA generation process"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ERROR = "error"

class ClauseStatus(str, Enum):
    """Status of a clause in the SPA generation process"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ERROR = "error"

class GenerationStatus(str, Enum):
    """Overall status of SPA generation"""
    INITIALIZING = "initializing"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"

# --- New Models for SPA Generation Status API ---

class SPAProgress(BaseModel):
    """Progress information for SPA generation"""
    sections_completed: int = Field(description="Number of sections completed", example=3)
    sections_total: int = Field(description="Total number of sections", example=14)
    current_section: Optional[str] = Field(default=None, description="Current section being generated", example="4")
    current_section_title: Optional[str] = Field(default=None, description="Title of current section", example="REPRESENTATIONS AND WARRANTIES OF THE COMPANY")
    progress_percentage: int = Field(description="Overall progress percentage", example=21)
    estimated_completion_time: Optional[str] = Field(default=None, description="Estimated time to completion", example="2-3 minutes")

class SectionStatusInfo(BaseModel):
    """Status information for a specific section"""
    section: str = Field(description="Section number", example="1")
    title: str = Field(description="Section title", example="DEFINITIONS AND INTERPRETATION")
    status: SectionStatus = Field(description="Current status of the section")
    clauses_done: int = Field(description="Number of clauses completed", example=15)
    clauses_total: int = Field(description="Total number of clauses in section", example=15)
    start_time: Optional[datetime] = Field(default=None, description="When section generation started")
    completion_time: Optional[datetime] = Field(default=None, description="When section was completed")
    estimated_words: Optional[int] = Field(default=None, description="Estimated word count for section", example=1200)
    actual_words: Optional[int] = Field(default=None, description="Actual word count (if completed)", example=1158)

class SPAGenerationStatusResponse(BaseModel):
    """Response model for SPA generation status API"""
    session_id: str = Field(..., description="Unique session identifier", example="abc123-def456-ghi789")
    overall_status: GenerationStatus = Field(..., description="Overall generation status")
    progress: SPAProgress = Field(..., description="Progress information")
    sections_status: List[SectionStatusInfo] = Field(..., description="Status of each section")
    last_updated: datetime = Field(..., description="When status was last updated")
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "abc123-def456-ghi789",
                "overall_status": "generating",
                "progress": {
                    "sections_completed": 3,
                    "sections_total": 14,
                    "current_section": "4",
                    "current_section_title": "REPRESENTATIONS AND WARRANTIES OF THE COMPANY",
                    "progress_percentage": 21,
                    "estimated_completion_time": "2-3 minutes"
                },
                "sections_status": [
                    {
                        "section": "1",
                        "title": "DEFINITIONS AND INTERPRETATION",
                        "status": "completed",
                        "clauses_done": 15,
                        "clauses_total": 15,
                        "start_time": "2024-01-17T10:30:00Z",
                        "completion_time": "2024-01-17T10:32:15Z",
                        "estimated_words": 1200,
                        "actual_words": 1158
                    },
                    {
                        "section": "4",
                        "title": "REPRESENTATIONS AND WARRANTIES OF THE COMPANY",
                        "status": "in_progress",
                        "clauses_done": 3,
                        "clauses_total": 25,
                        "start_time": "2024-01-17T10:34:00Z",
                        "completion_time": None,
                        "estimated_words": 3500,
                        "actual_words": None
                    }
                ],
                "last_updated": "2024-01-17T10:34:30Z"
            }
        }

# --- New Models for SPA Section Content API ---

class ClauseContent(BaseModel):
    """Content and metadata for a specific clause"""
    clause: str = Field(..., description="Clause number", example="1.1")
    title: str = Field(..., description="Clause title", example="Definitions")
    status: ClauseStatus = Field(..., description="Current status of the clause")
    content: str = Field(..., description="Actual clause content (markdown)", example="### 1.1 Definitions\n\nIn this Agreement...")
    word_count: Optional[int] = Field(None, description="Word count of clause", example=245)
    generation_time: Optional[float] = Field(None, description="Time taken to generate (seconds)", example=3.2)
    quality_score: Optional[float] = Field(None, description="Quality score (0-10)", example=8.7)

class SectionContent(BaseModel):
    """Content and metadata for a specific section"""
    section: str = Field(..., description="Section number", example="1")
    title: str = Field(..., description="Section title", example="DEFINITIONS AND INTERPRETATION")
    status: SectionStatus = Field(..., description="Current status of the section")
    content: str = Field(..., description="Full section content (markdown)", example="## 1. DEFINITIONS AND INTERPRETATION\n\n### 1.1 Definitions...")
    clauses: List[ClauseContent] = Field(..., description="List of clauses in this section")
    word_count: Optional[int] = Field(None, description="Total word count of section", example=1158)
    estimated_pages: Optional[float] = Field(None, description="Estimated pages for section", example=3.9)

class SPASectionResponse(BaseModel):
    """Response model for SPA section content API"""
    session_id: str = Field(..., description="Unique session identifier", example="abc123-def456-ghi789")
    sections: List[SectionContent] = Field(..., description="List of sections with content")
    total_sections: int = Field(..., description="Total number of sections", example=14)
    completed_sections: int = Field(..., description="Number of completed sections", example=3)
    total_word_count: int = Field(..., description="Total word count of completed sections", example=3456)
    estimated_final_pages: Optional[int] = Field(None, description="Estimated final document pages", example=85)
    last_updated: datetime = Field(..., description="When content was last updated")
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "abc123-def456-ghi789",
                "sections": [
                    {
                        "section": "1",
                        "title": "DEFINITIONS AND INTERPRETATION",
                        "status": "completed",
                        "content": "## 1. DEFINITIONS AND INTERPRETATION\n\n### 1.1 Definitions\n\nIn this Agreement...",
                        "clauses": [
                            {
                                "clause": "1.1",
                                "title": "Definitions",
                                "status": "completed",
                                "content": "### 1.1 Definitions\n\nIn this Agreement, the following terms shall have the meanings set forth below...",
                                "word_count": 245,
                                "generation_time": 3.2,
                                "quality_score": 8.7
                            }
                        ],
                        "word_count": 1158,
                        "estimated_pages": 3.9
                    }
                ],
                "total_sections": 14,
                "completed_sections": 3,
                "total_word_count": 3456,
                "estimated_final_pages": 85,
                "last_updated": "2024-01-17T10:34:30Z"
            }
        }

# --- Existing Models (unchanged) ---

class DraftingRequest(BaseModel):
    prompt: str
    file_id: Optional[str] = None
    document_type: Optional[DocumentType] = None
    party_a: Optional[str] = None
    party_b: Optional[str] = None
    jurisdiction: Optional[str] = None
    effective_date: Optional[str] = None

class AgentActivity(BaseModel):
    id: str
    agent: str
    agent_type: AgentType
    activity: str
    status: AgentStatus
    timestamp: datetime = Field(default_factory=datetime.now)
    details: Optional[Dict[str, Any]] = None

class LegalReference(BaseModel):
    id: str
    title: str
    type: str  # "Case Law", "Statute", "Legal Principle", etc.
    relevance: str  # "High", "Medium", "Low"
    summary: str
    citation: str
    url: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class AuditEntry(BaseModel):
    id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    action: str
    agent: str
    details: str
    session_id: Optional[str] = None

class DocumentSection(BaseModel):
    id: str
    title: str
    content: str
    order: int
    agent_type: AgentType
    status: str = "draft"

class DraftingResponse(BaseModel):
    session_id: str
    status: str
    current_document: str
    agents: List[AgentActivity]
    legal_references: List[LegalReference]
    audit_trail: List[AuditEntry]
    document_sections: List[DocumentSection] = []
    metadata: Dict[str, Any] = {}

class StreamingEvent(BaseModel):
    event: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)

class OpenAIReasoningStep(BaseModel):
    step_type: str
    content: str
    agent_type: Optional[AgentType] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class UploadedDocument(BaseModel):
    file_id: str
    filename: str
    extracted_text: str
    file_path: str
    upload_timestamp: datetime = Field(default_factory=datetime.now) 