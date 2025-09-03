"""
Contextual Memory Service for Dynamic SPA Generation

This service maintains contextual information across iterative clause generation
to ensure coherence and consistency in the final document.
"""

import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
from .redis_service import RedisService
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)

@dataclass
class LOIContext:
    """Context extracted from Letter of Intent"""
    session_id: str
    loi_text: str
    parties: Dict[str, Any]
    transaction_type: str
    industry: str
    business_description: str
    financial_terms: Dict[str, Any]
    key_provisions: List[str]
    risk_factors: List[str]
    special_considerations: List[str]
    extracted_date: str

@dataclass
class ClauseContext:
    """Context for individual clause generation"""
    clause_id: str
    section_name: str
    clause_content: str
    dependencies: List[str]
    cross_references: List[str]
    generation_context: Dict[str, Any]
    generated_date: str
    llm_model: str
    tokens_used: int

@dataclass
class DocumentContext:
    """Overall document context and generation state"""
    session_id: str
    document_type: str
    total_sections: int
    completed_sections: List[str]
    pending_sections: List[str]
    global_variables: Dict[str, Any]
    document_style: str
    complexity_level: str
    target_length: str
    generation_strategy: str

class ContextualMemoryService:
    """
    Service for managing contextual memory across dynamic SPA generation
    """
    
    def __init__(self):
        self.redis_service = RedisService()
        
    def create_session(self, loi_text: str, session_id: str = None) -> str:
        """
        Create a new generation session with LOI analysis
        """
        if not session_id:
            session_id = str(uuid.uuid4())
            
        logger.info(f"Creating contextual memory session: {session_id}")
        
        # Initialize session data
        session_data = {
            "session_id": session_id,
            "created_at": datetime.now().isoformat(),
            "status": "initialized",
            "loi_text": loi_text,
            "clauses_generated": {},
            "document_context": {},
            "generation_history": []
        }
        
        # Store session data using document storage
        self.redis_service.store_document(f"spa_generation:{session_id}", session_data)
        return session_id
    
    def analyze_and_store_loi_context(self, session_id: str, loi_analysis: Dict[str, Any]) -> LOIContext:
        """
        Store comprehensive LOI analysis for context
        """
        loi_context = LOIContext(
            session_id=session_id,
            loi_text=loi_analysis.get("loi_text", ""),
            parties=loi_analysis.get("parties", {}),
            transaction_type=loi_analysis.get("transaction_type", "stock_purchase"),
            industry=loi_analysis.get("industry", "technology"),
            business_description=loi_analysis.get("business_description", ""),
            financial_terms=loi_analysis.get("financial_terms", {}),
            key_provisions=loi_analysis.get("key_provisions", []),
            risk_factors=loi_analysis.get("risk_factors", []),
            special_considerations=loi_analysis.get("special_considerations", []),
            extracted_date=datetime.now().isoformat()
        )
        
        # Store LOI context
        self.redis_service.store_document(f"loi_context:{session_id}", asdict(loi_context))
        
        logger.info(f"Stored LOI context for session {session_id}")
        return loi_context
    
    def get_loi_context(self, session_id: str) -> Optional[LOIContext]:
        """
        Retrieve LOI context for a session
        """
        try:
            context_data = self.redis_service.get_document(f"loi_context:{session_id}")
            
            if context_data:
                return LOIContext(**context_data)
            return None
        except Exception as e:
            logger.error(f"Error retrieving LOI context: {str(e)}")
            return None
    
    def store_generated_clause(self, session_id: str, section_name: str, clause_content: str, 
                             generation_context: Dict[str, Any]) -> ClauseContext:
        """
        Store a generated clause with its context
        """
        clause_id = f"{session_id}:{section_name}:{uuid.uuid4().hex[:8]}"
        
        clause_context = ClauseContext(
            clause_id=clause_id,
            section_name=section_name,
            clause_content=clause_content,
            dependencies=generation_context.get("dependencies", []),
            cross_references=generation_context.get("cross_references", []),
            generation_context=generation_context,
            generated_date=datetime.now().isoformat(),
            llm_model=generation_context.get("llm_model", "unknown"),
            tokens_used=generation_context.get("tokens_used", 0)
        )
        
        # Store clause context
        self.redis_service.store_document(f"clause:{clause_id}", asdict(clause_context))
        
        # Update session with new clause
        try:
            session_data = self.redis_service.get_document(f"spa_generation:{session_id}") or {}
            
            if "clauses_generated" not in session_data:
                session_data["clauses_generated"] = {}
            
            session_data["clauses_generated"][section_name] = clause_id
            session_data["last_updated"] = datetime.now().isoformat()
            
            self.redis_service.store_document(f"spa_generation:{session_id}", session_data)
        except Exception as e:
            logger.error(f"Error updating session data: {str(e)}")
        
        logger.info(f"Stored clause for section {section_name} in session {session_id}")
        return clause_context
    
    def get_clause_context(self, clause_id: str) -> Optional[ClauseContext]:
        """
        Retrieve clause context
        """
        try:
            clause_data = self.redis_service.get_document(f"clause:{clause_id}")
            
            if clause_data:
                return ClauseContext(**clause_data)
            return None
        except Exception as e:
            logger.error(f"Error retrieving clause context: {str(e)}")
            return None
    
    def get_all_generated_clauses(self, session_id: str) -> Dict[str, ClauseContext]:
        """
        Get all generated clauses for a session
        """
        try:
            session_data = self.redis_service.get_document(f"spa_generation:{session_id}") or {}
            
            clauses = {}
            clause_ids = session_data.get("clauses_generated", {})
            
            for section_name, clause_id in clause_ids.items():
                clause_context = self.get_clause_context(clause_id)
                if clause_context:
                    clauses[section_name] = clause_context
                    
            return clauses
        except Exception as e:
            logger.error(f"Error retrieving generated clauses: {str(e)}")
            return {}
    
    def get_generation_context(self, session_id: str, section_name: str) -> Dict[str, Any]:
        """
        Get comprehensive context for generating a specific section
        """
        # Get LOI context
        loi_context = self.get_loi_context(session_id)
        
        # Get already generated clauses
        generated_clauses = self.get_all_generated_clauses(session_id)
        
        # Get document context
        doc_context = self.get_document_context(session_id)
        
        # Build comprehensive context
        generation_context = {
            "session_id": session_id,
            "target_section": section_name,
            "loi_context": asdict(loi_context) if loi_context else {},
            "document_context": asdict(doc_context) if doc_context else {},
            "previously_generated_sections": list(generated_clauses.keys()),
            "cross_references": self._find_cross_references(section_name, generated_clauses),
            "dependencies": self._find_dependencies(section_name, generated_clauses),
            "section_requirements": self._get_section_requirements(section_name),
            "style_guidelines": self._get_style_guidelines(session_id),
            "complexity_level": doc_context.complexity_level if doc_context else "standard"
        }
        
        logger.info(f"Generated context for section {section_name} in session {session_id}")
        return generation_context
    
    def store_document_context(self, session_id: str, document_context: Dict[str, Any]) -> DocumentContext:
        """
        Store overall document generation context
        """
        doc_context = DocumentContext(
            session_id=session_id,
            document_type=document_context.get("document_type", "SPA"),
            total_sections=document_context.get("total_sections", 24),
            completed_sections=document_context.get("completed_sections", []),
            pending_sections=document_context.get("pending_sections", []),
            global_variables=document_context.get("global_variables", {}),
            document_style=document_context.get("document_style", "comprehensive"),
            complexity_level=document_context.get("complexity_level", "standard"),
            target_length=document_context.get("target_length", "100+ pages"),
            generation_strategy=document_context.get("generation_strategy", "iterative")
        )
        
        self.redis_service.store_document(f"document_context:{session_id}", asdict(doc_context))
        
        return doc_context
    
    def get_document_context(self, session_id: str) -> Optional[DocumentContext]:
        """
        Retrieve document context
        """
        try:
            doc_data = self.redis_service.get_document(f"document_context:{session_id}")
            
            if doc_data:
                return DocumentContext(**doc_data)
            return None
        except Exception as e:
            logger.error(f"Error retrieving document context: {str(e)}")
            return None
    
    def update_generation_progress(self, session_id: str, completed_section: str):
        """
        Update generation progress
        """
        doc_context = self.get_document_context(session_id)
        if doc_context:
            if completed_section not in doc_context.completed_sections:
                doc_context.completed_sections.append(completed_section)
            
            if completed_section in doc_context.pending_sections:
                doc_context.pending_sections.remove(completed_section)
            
            # Update in Redis
            self.redis_service.store_document(f"document_context:{session_id}", asdict(doc_context))
            
            logger.info(f"Updated progress: {completed_section} completed in session {session_id}")
    
    def _find_cross_references(self, section_name: str, generated_clauses: Dict[str, ClauseContext]) -> List[str]:
        """
        Find cross-references relevant to the current section
        """
        cross_refs = []
        
        # Define cross-reference relationships
        cross_ref_map = {
            "purchase_price_section": ["definitions_section", "closing_section"],
            "indemnification_section": ["representations_section", "liability_limitations_section"],
            "closing_section": ["conditions_precedent", "purchase_price_section"],
            "representations_section": ["disclosure_section", "indemnification_section"]
        }
        
        related_sections = cross_ref_map.get(section_name, [])
        for related_section in related_sections:
            if related_section in generated_clauses:
                cross_refs.append(related_section)
                
        return cross_refs
    
    def _find_dependencies(self, section_name: str, generated_clauses: Dict[str, ClauseContext]) -> List[str]:
        """
        Find dependencies for the current section
        """
        dependencies = []
        
        # Define dependency relationships
        dependency_map = {
            "sale_and_purchase_section": ["definitions_section"],
            "purchase_price_section": ["definitions_section", "sale_and_purchase_section"],
            "closing_section": ["conditions_precedent", "purchase_price_section"],
            "indemnification_section": ["representations_section", "definitions_section"]
        }
        
        required_deps = dependency_map.get(section_name, [])
        for dep in required_deps:
            if dep in generated_clauses:
                dependencies.append(dep)
                
        return dependencies
    
    def _get_section_requirements(self, section_name: str) -> Dict[str, Any]:
        """
        Get specific requirements for each section
        """
        requirements_map = {
            "definitions_section": {
                "min_definitions": 20,
                "include_financial_terms": True,
                "include_legal_terms": True,
                "style": "alphabetical"
            },
            "purchase_price_section": {
                "include_adjustments": True,
                "include_escrow": True,
                "include_earnout": True,
                "calculation_detail": "comprehensive"
            },
            "representations_section": {
                "categories": ["fundamental", "financial", "operational", "legal"],
                "survival_periods": True,
                "materiality_qualifiers": True
            },
            "indemnification_section": {
                "include_survival": True,
                "include_caps": True,
                "include_baskets": True,
                "claims_procedures": True
            }
        }
        
        return requirements_map.get(section_name, {})
    
    def _get_style_guidelines(self, session_id: str) -> Dict[str, Any]:
        """
        Get style guidelines for the document
        """
        return {
            "tone": "formal_legal",
            "detail_level": "comprehensive",
            "clause_structure": "detailed_subsections",
            "cross_referencing": "extensive",
            "defined_terms": "capitalize_and_quote"
        }
    
    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """
        Get comprehensive session summary
        """
        loi_context = self.get_loi_context(session_id)
        doc_context = self.get_document_context(session_id)
        generated_clauses = self.get_all_generated_clauses(session_id)
        
        return {
            "session_id": session_id,
            "loi_context": asdict(loi_context) if loi_context else None,
            "document_context": asdict(doc_context) if doc_context else None,
            "generated_clauses_count": len(generated_clauses),
            "completed_sections": list(generated_clauses.keys()),
            "total_content_length": sum(len(clause.clause_content) for clause in generated_clauses.values()),
            "generation_status": "in_progress" if doc_context and doc_context.pending_sections else "completed"
        } 