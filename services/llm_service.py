import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import logging
from typing import Dict, Any, Optional
from services.openai_client import OpenAIClient
from config import config

class LLMService:
    """Unified LLM service for legal drafting agents using OpenAI GPT-3.5 only (no Bedrock)."""
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.LLMService")
        self.openai_client = OpenAIClient()

    async def generate_legal_content(self, agent_type: str, content_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate legal content (clauses, sections, etc.) using OpenAI GPT-3.5 only."""
        return await self.openai_client.generate_legal_content(agent_type, content_type, parameters)

    async def analyze_document(self, document_text: str, analysis_type: str, custom_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Analyze document for various purposes using OpenAI GPT-3.5 only."""
        return await self.openai_client.analyze_document(document_text, analysis_type, custom_prompt=custom_prompt)

    async def extract_document_information(self, document_text: str, document_type: str) -> Dict[str, Any]:
        """Extract structured information from a document using OpenAI GPT-3.5 only."""
        return await self.openai_client.extract_document_information(document_text, document_type) 

    async def classify_document(self, content: str) -> Dict[str, Any]:
        """Classify the document type and return a normalized label with confidence."""
        return await self.openai_client.classify_document(content)

    async def extract_semantic_sections(self, document_text: str) -> Dict[str, Any]:
        """Return semantic sections with start/end positions, titles, and levels."""
        return await self.openai_client.extract_semantic_sections(document_text)

    async def extract_chunk_facts(self, chunk_text: str, document_type: str) -> Dict[str, Any]:
        """Extract semantically discovered facts from a chunk for the given doc type."""
        return await self.openai_client.extract_chunk_facts(chunk_text, document_type)

    async def aggregate_facts(self, facts: list, document_type: str) -> Dict[str, Any]:
        """Aggregate discovered facts into ultra-rich metadata without hardcoded fields."""
        return await self.openai_client.aggregate_facts(facts, document_type)

    async def extract_cap_table(self, document_text: str) -> Dict[str, Any]:
        """Extract cap table rows (LLM-assisted)."""
        return await self.openai_client.extract_cap_table(document_text)

    async def classify_sentences(self, chunk_text: str) -> Dict[str, Any]:
        """Classify sentences by clause type for fine-grained labeling."""
        return await self.openai_client.classify_sentences(chunk_text)

    async def single_pass_ultra_extraction(self, document_text: str, document_type: str) -> Dict[str, Any]:
        """Single LLM call that returns ultra-rich metadata: sections, facts, aggregation, cap table, and schema in one JSON.
        Used when config.SINGLE_PASS_EXTRACTION is true.
        """
        return await self.openai_client.single_pass_ultra_extraction(document_text, document_type)