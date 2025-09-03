"""
Legal Document Drafting Backend

This package provides an agentic legal document drafting system that uses
OpenAI's Deep Research API to create comprehensive legal documents.

Main Components:
- OpenAI Service: Integrates with Deep Research API for document generation
- Document Processor: Handles document uploads and text extraction
- Drafting Orchestrator: Coordinates the entire drafting process
- Models: Pydantic models for data structures
"""

from .main import app
from .models import (
    DocumentType,
    AgentType,
    AgentStatus,
    DraftingRequest,
    AgentActivity,
    LegalReference,
    AuditEntry
)

__version__ = "1.0.0"
__author__ = "Qlaws AI"
__description__ = "Legal Document Drafting Backend with OpenAI Deep Research" 