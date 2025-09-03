import logging
import json
import os
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
from pathlib import Path

# LangGraph import
from langgraph.graph import StateGraph, START, END

# Import existing services
from optimized_spa_generator import OptimizedSPAGenerator
from services.openai_service import OpenAIService
from services.data_mapping_service import DataMappingService

# LangSmith imports (new from graph_builder1.py) - Optional with fallbacks
try:
    from services.langsmith_service import (
        trace_agent_operation,
        create_trace_metadata,
        create_trace_tags
    )
    LANGSMITH_AVAILABLE = True
except ImportError:
    # Fallback decorators that do nothing
    def trace_agent_operation(agent_name: str, operation_name: str):
        def decorator(func):
            return func
        return decorator
    
    def create_trace_metadata():
        return {}
    
    def create_trace_tags():
        return []
    
    LANGSMITH_AVAILABLE = False

try:
    from services.prompt_builder_service import (
        PromptBuilder,
        StructuredContext,
        ExampleClause,
    )
    PROMPT_BUILDER_AVAILABLE = True
except ImportError:
    # Fallback classes
    class PromptBuilder:
        def build_clause_prompt(self, article_number, clause_number, instruction, context, examples):
            return f"Generate {clause_number} for article {article_number}: {instruction}"
    
    class StructuredContext:
        def __init__(self, loi_analysis, clean_fields, transaction_context, legal_themes):
            self.loi_analysis = loi_analysis
            self.clean_fields = clean_fields
            self.transaction_context = transaction_context
            self.legal_themes = legal_themes
    
    class ExampleClause:
        def __init__(self, citation, category, text):
            self.citation = citation
            self.category = category
            self.text = text
    
    PROMPT_BUILDER_AVAILABLE = False

try:
    from services.clause_example_selector import ClauseExampleSelector
    CLAUSE_SELECTOR_AVAILABLE = True
except ImportError:
    # Fallback class
    class ClauseExampleSelector:
        def select_examples(self, clause_library, article_key, intent_text, max_examples=3):
            return []
    
    CLAUSE_SELECTOR_AVAILABLE = False

try:
    from services.semantic_search_service import SemanticSearchService
    SEMANTIC_SEARCH_AVAILABLE = True
except ImportError:
    # Fallback class
    class SemanticSearchService:
        def search(self, query_text, corpus_texts, top_k=10):
            return [(i, 0.5) for i in range(min(top_k, len(corpus_texts)))]
    
    SEMANTIC_SEARCH_AVAILABLE = False

# --- Enhanced State Definition ---
@dataclass
class SPAOrchestrationState:
    loi_data: str
    final_data: Optional[Dict[str, Any]] = field(default=None)
    clause_library: Optional[Dict[str, List[Dict[str, Any]]]] = field(default=None)
    analysis: Optional[Dict[str, Any]] = field(default=None)
    prompts: Dict[str, str] = field(default_factory=dict)
    generated_clauses: Dict[str, str] = field(default_factory=dict)
    clause_mapping: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    validation_results: Optional[Dict[str, Any]] = field(default=None)
    errors: list = field(default_factory=list)

# --- Section-by-Section State Definition (new from graph_builder1.py) ---
@dataclass 
class SectionState:
    section_number: int
    section_title: str
    clause_numbers: List[int]
    final_data: Dict[str, Any]
    section_clause_library: Optional[List[Dict[str, Any]]] = field(default=None)
    section_analysis: Optional[Dict[str, Any]] = field(default=None) 
    section_prompts: Dict[str, str] = field(default_factory=dict)
    section_generated_clauses: Dict[str, str] = field(default_factory=dict)
    section_relevant_clauses: List[Dict[str, Any]] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

# --- Utility Functions ---
def validate_consolidated_data(final_data: Optional[Dict[str, Any]]) -> None:
    """
    Validate that we have proper consolidated data (not just primary extraction)
    """
    if not final_data:
        logging.warning("⚠️ No final_data provided")
        return
    
    # Check for consolidation markers
    has_consolidation_timestamp = "consolidation_timestamp" in final_data
    has_source_breakdown = "source_breakdown" in final_data
    has_statistics = "statistics" in final_data
    
    if has_consolidation_timestamp and has_source_breakdown:
        logging.info("✅ Confirmed consolidated data with source breakdown")
        if has_statistics:
            stats = final_data["statistics"]
            original_count = stats.get("original_found_count", 0)
            secondary_count = stats.get("secondary_found_count", 0)
            total_count = stats.get("total_found_count", 0)
            completion_pct = stats.get("completion_percentage", 0)
            logging.info(f"📊 Consolidation stats: {original_count} original + {secondary_count} secondary = {total_count} total ({completion_pct:.1f}% complete)")
    else:
        logging.warning("⚠️ Data appears to be from primary extraction only (missing consolidation markers)")
    
    # Log field count
    found_fields = final_data.get("found_fields", {})
    logging.info(f"📋 Using {len(found_fields)} total fields for SPA generation")

def load_clause_library() -> Dict[str, List[Dict[str, Any]]]:
    """
    Load all clause library JSON files from the clause_library_jsons directory
    """
    clause_library = {}
    library_dir = Path("clause_library_jsons")
    
    if not library_dir.exists():
        logging.warning(f"Clause library directory {library_dir} not found")
        return {}
    
    try:
        for json_file in library_dir.glob("*.json"):
            if json_file.name.startswith("article_") and not json_file.name.endswith("_[MISSING_DATA].json"):
                article_name = json_file.stem
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        clauses = json.load(f)
                    clause_library[article_name] = clauses
                    logging.info(f"Loaded {len(clauses)} clauses from {article_name}")
                except Exception as e:
                    logging.error(f"Failed to load {json_file}: {e}")
        
        logging.info(f"Successfully loaded clause library with {len(clause_library)} articles")
        return clause_library
    
    except Exception as e:
        logging.error(f"Error loading clause library: {e}")
        return {}

def load_single_section_clause_library(section_number: int) -> List[Dict[str, Any]]:
    """
    Load clause library for ONLY a specific section/article - memory efficient approach
    """
    library_dir = Path("clause_library_jsons")
    article_file = library_dir / f"article_{section_number}.json"
    
    if not article_file.exists():
        logging.warning(f"No clause library found for section {section_number}")
        return []
    
    try:
        with open(article_file, 'r', encoding='utf-8') as f:
            clauses = json.load(f)
        logging.info(f"✅ Loaded {len(clauses)} clauses for section {section_number} only")
        return clauses
    except Exception as e:
        logging.error(f"Failed to load clause library for section {section_number}: {e}")
        return []

def get_section_structure() -> Dict[int, List[int]]:
    """
    Get the SPA section structure - defines which clauses belong to each article
    """
    return {
        0: [1, 2],  # Introduction
        1: [1, 2, 3],
        2: [1, 2, 3, 4, 5], 
        3: [2],
        4: [1, 2, 3, 4, 5],
        5: [1, 2, 3, 4, 5, 6, 7],
        6: [1, 2, 3, 4, 5],
        7: [1, 2],
        8: [1, 2],
        9: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
        10: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        11: [1, 2],
        12: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        13: [1],
        14: [1, 2, 3, 4, 5],
        15: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    }

def find_relevant_clauses(final_data: Dict[str, Any], clause_library: Dict[str, List[Dict[str, Any]]], article: str) -> List[Dict[str, Any]]:
    """
    Find clauses relevant to the LOI data based on keywords, categories, and extracted fields
    Enhanced with semantic search from graph_builder1.py
    """
    relevant_clauses = []
    
    if not clause_library or article not in clause_library:
        return relevant_clauses
    
    # Extract key information from final_data
    found_fields = final_data.get("found_fields", {})
    transaction_info = {}
    
    for field_name, field_data in found_fields.items():
        # Handle rich data structures safely
        if isinstance(field_data, dict):
            raw_value = field_data.get("value", "")
            if isinstance(raw_value, dict):
                # For nested dict values, try to extract a meaningful string
                if 'normalized' in raw_value:
                    value = str(raw_value['normalized']).lower()
                elif 'value' in raw_value:
                    value = str(raw_value['value']).lower()
                else:
                    value = str(raw_value).lower()
            else:
                value = str(raw_value).lower() if raw_value else ""
        else:
            value = str(field_data).lower() if field_data else ""
        
        transaction_info[field_name.lower()] = value
    
    # Key terms to look for based on LOI content
    key_terms = set()
    for field_name, field_data in found_fields.items():
        # Safely extract text for keyword analysis
        text_value = ""
        if isinstance(field_data, dict):
            raw_value = field_data.get("value", "")
            if isinstance(raw_value, dict):
                # For nested dict values, try to extract text
                if 'normalized' in raw_value:
                    text_value = str(raw_value['normalized'])
                elif 'value' in raw_value:
                    text_value = str(raw_value['value'])
            elif isinstance(raw_value, str):
                text_value = raw_value
            else:
                text_value = str(raw_value)
        else:
            text_value = str(field_data) if field_data else ""
        
        if text_value:
            key_terms.update(text_value.lower().split())
    
    # Add common transaction keywords
    key_terms.update(["purchase", "sale", "shares", "agreement", "closing", "price", "warranty"])
    
    # Prepare semantic search query text from available data
    query_parts = []
    if final_data:
        ff = final_data.get("found_fields", {})
        for field_name, field_data in ff.items():
            val = field_data.get("value")
            if isinstance(val, str) and val:
                query_parts.append(f"{field_name}: {val}")
    query_text = " | ".join(query_parts) or "share purchase agreement clause selection"

    # Semantic search across clause texts to pre-rank
    try:
        if SEMANTIC_SEARCH_AVAILABLE:
            search_service = SemanticSearchService()
            corpus_texts = [c.get("full_text", "") for c in clause_library[article]]
            semantic_ranked = search_service.search(query_text, corpus_texts, top_k=len(corpus_texts))
            index_to_semantic_score = {idx: score for idx, score in semantic_ranked}
        else:
            index_to_semantic_score = {}
    except Exception:
        index_to_semantic_score = {}

    # Find matching clauses (combined scoring)
    for idx, clause in enumerate(clause_library[article]):
        clause_score = 0.0

        # Keyword overlap
        clause_keywords = [kw.lower() for kw in clause.get("keywords", [])]
        matching_keywords = key_terms.intersection(set(clause_keywords))
        clause_score += float(len(matching_keywords)) * 3.0
        
        # Text contains relevant terms
        clause_text = clause.get("full_text", "").lower()
        for term in key_terms:
            if term in clause_text:
                clause_score += 1.0
        
        # Category relevance
        category = clause.get("category", "").lower()
        if "purchase" in transaction_info.get("transaction type", "") and "purchase" in category:
            clause_score += 5.0
        
        # Add semantic score (scaled)
        sem_score = index_to_semantic_score.get(idx, 0.0)
        clause_score += float(sem_score) * 10.0  # weight embeddings

        if clause_score > 0:
            clause["relevance_score"] = clause_score
            relevant_clauses.append(clause)
    
    # Sort by relevance score (highest first)
    relevant_clauses.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
    
    return relevant_clauses

# --- Section-by-Section Processing Functions (new from graph_builder1.py) ---
def process_single_section(section_state: SectionState) -> SectionState:
    """
    Process a single section completely: load clause library, extract, build prompts, generate
    """
    try:
        logging.info(f"🔄 Processing section {section_state.section_number}: {section_state.section_title}")
        
        # Step 1: Load ONLY this section's clause library 
        section_state.section_clause_library = load_single_section_clause_library(section_state.section_number)
        logging.info(f"📚 Loaded {len(section_state.section_clause_library)} clauses for section {section_state.section_number}")
        
        # Step 2: Do section-specific analysis and extraction
        section_state = analyze_section_context(section_state)
        
        # Step 3: Find relevant clauses for this section only
        section_state = find_section_relevant_clauses(section_state)
        
        # Step 4: Build prompts for this section only
        section_state = build_section_prompts(section_state)
        
        # Step 5: Generate clauses for this section only
        section_state = generate_section_clauses(section_state)
        
        logging.info(f"✅ Section {section_state.section_number} processing complete")
        
    except Exception as e:
        error_msg = f"Section {section_state.section_number} processing failed: {e}"
        section_state.errors.append(error_msg)
        logging.error(error_msg)
    
    return section_state

def analyze_section_context(section_state: SectionState) -> SectionState:
    """
    Extract and analyze context specifically relevant to this section
    """
    try:
        logging.info(f"🔍 Analyzing context for section {section_state.section_number}")
        
        data_mapper = DataMappingService()
        
        # Get ALL available fields dynamically
        structured_fields = data_mapper.extract_clean_data(section_state.final_data)
        
        # Create section-specific analysis
        found_fields = section_state.final_data.get("found_fields", {})
        
        # Filter fields that are most relevant to this section
        section_relevant_fields = filter_fields_by_section(structured_fields, section_state.section_number)
        
        section_state.section_analysis = {
            "section_number": section_state.section_number,
            "section_title": section_state.section_title,
            "all_available_fields": structured_fields,
            "section_relevant_fields": section_relevant_fields,
            "clause_numbers": section_state.clause_numbers,
            "completion_rate": section_state.final_data.get("completion_rate", 0),
            "field_count": len(structured_fields),
            "section_field_count": len(section_relevant_fields)
        }
        
        logging.info(f"📊 Section {section_state.section_number}: {len(section_relevant_fields)}/{len(structured_fields)} fields relevant")
        
    except Exception as e:
        error_msg = f"Section {section_state.section_number} context analysis failed: {e}"
        section_state.errors.append(error_msg)
        logging.error(error_msg)
    
    return section_state

def filter_fields_by_section(all_fields: Dict[str, str], section_number: int) -> Dict[str, str]:
    """
    Filter fields that are most relevant to a specific section
    """
    # Define section-specific field relevance
    section_field_mapping = {
        0: ["seller", "buyer", "target", "transaction", "summary"],  # Introduction
        1: ["seller", "buyer", "target", "company", "purchase", "shares"],  # Definitions
        2: ["purchase", "price", "consideration", "shares", "equity"],  # Purchase and Sale
        3: ["price", "payment", "closing", "adjustment"],  # Purchase Price
        4: ["closing", "date", "conditions", "satisfaction"],  # Closing
        5: ["warranty", "representation", "seller", "target"],  # Representations
        6: ["warranty", "representation", "buyer"],  # Buyer Representations  
        7: ["covenant", "conduct", "business"],  # Covenants
        8: ["indemnity", "indemnification", "loss", "damage"],  # Indemnification
        9: ["termination", "breach", "default"],  # Termination
        10: ["dispute", "resolution", "arbitration", "governing"],  # Dispute Resolution
        11: ["notice", "communication", "address"],  # Notices
        12: ["general", "miscellaneous", "entire", "agreement"],  # General Provisions
        13: ["execution", "signature", "counterpart"],  # Execution
        14: ["schedule", "exhibit", "attachment"],  # Schedules
        15: ["signature", "execution", "date"]  # Signature Pages
    }
    
    relevant_patterns = section_field_mapping.get(section_number, [])
    
    # Filter fields that contain relevant keywords
    filtered_fields = {}
    for field_name, field_value in all_fields.items():
        if any(pattern.lower() in field_name.lower() for pattern in relevant_patterns):
            filtered_fields[field_name] = field_value
        elif section_number in [0, 1, 12]:  # Introduction, Definitions, General - include all key fields
            if any(key in field_name.lower() for key in ["seller", "buyer", "target", "company", "price", "date"]):
                filtered_fields[field_name] = field_value
    
    # Always include critical transaction fields for all sections
    critical_fields = ["seller_name", "buyer_name", "target_company_name", "purchase_price", "closing_date"]
    for field in critical_fields:
        if field in all_fields:
            filtered_fields[field] = all_fields[field]
    
    # If no specific fields found, include the most important ones
    if not filtered_fields:
        priority_fields = ["seller_name", "buyer_name", "purchase_price", "target_company_name"]
        for field in priority_fields:
            if field in all_fields:
                filtered_fields[field] = all_fields[field]
    
    return filtered_fields

def find_section_relevant_clauses(section_state: SectionState) -> SectionState:
    """
    Find clauses relevant to this specific section using semantic search
    """
    try:
        if not section_state.section_clause_library:
            logging.warning(f"No clause library for section {section_state.section_number}")
            return section_state
        
        logging.info(f"🔍 Finding relevant clauses for section {section_state.section_number}")
        
        # Create section-specific search query
        section_fields = section_state.section_analysis.get("section_relevant_fields", {}) if section_state.section_analysis else {}
        query_parts = []
        
        for field_name, field_value in section_fields.items():
            if field_value:
                query_parts.append(f"{field_name}: {field_value}")
        
        # Add section-specific intent
        section_intent = f"Article {section_state.section_number} {section_state.section_title} share purchase agreement"
        query_text = f"{section_intent} | " + " | ".join(query_parts)
        
        # Semantic search across clause texts
        try:
            if SEMANTIC_SEARCH_AVAILABLE:
                search_service = SemanticSearchService()
                corpus_texts = [c.get("full_text", "") for c in section_state.section_clause_library]
                semantic_ranked = search_service.search(query_text, corpus_texts, top_k=min(10, len(corpus_texts)))
                
                # Get top relevant clauses for this section
                for idx, score in semantic_ranked[:5]:  # Top 5 most relevant
                    if idx < len(section_state.section_clause_library):
                        clause = section_state.section_clause_library[idx].copy()
                        clause["relevance_score"] = float(score)
                        section_state.section_relevant_clauses.append(clause)
            else:
                # Fallback: use first few clauses
                section_state.section_relevant_clauses = section_state.section_clause_library[:3]
            
            logging.info(f"📋 Found {len(section_state.section_relevant_clauses)} relevant clauses for section {section_state.section_number}")
            
        except Exception as search_err:
            logging.warning(f"Semantic search failed for section {section_state.section_number}: {search_err}")
            # Fallback: use first few clauses
            section_state.section_relevant_clauses = section_state.section_clause_library[:3]
        
    except Exception as e:
        error_msg = f"Section {section_state.section_number} clause relevance finding failed: {e}"
        section_state.errors.append(error_msg)
        logging.error(error_msg)
    
    return section_state

def build_section_prompts(section_state: SectionState) -> SectionState:
    """
    Build prompts specifically for this section using dynamic prompt builder
    """
    try:
        logging.info(f"🔨 Building prompts for section {section_state.section_number}")
        
        # Get structured fields for this section
        section_fields = section_state.section_analysis.get("section_relevant_fields", {}) if section_state.section_analysis else {}
        all_fields = section_state.section_analysis.get("all_available_fields", {}) if section_state.section_analysis else {}
        
        # Create structured context for prompt builder
        builder_context = StructuredContext(
            loi_analysis=section_state.section_analysis or {},
            clean_fields=all_fields,  # All available fields
            transaction_context=section_fields,  # Section-specific fields
            legal_themes=[f"Article {section_state.section_number}", section_state.section_title, "share purchase agreement"]
        )
        
        # Convert relevant clauses to examples
        examples = []
        for clause in section_state.section_relevant_clauses:
            examples.append(ExampleClause(
                citation=clause.get("source", None),
                category=clause.get("category", None),
                text=clause.get("full_text", "")
            ))
        
        prompt_builder = PromptBuilder()
        
        # Build prompts for each clause in this section
        for clause_num in section_state.clause_numbers:
            method = f"get_article_{section_state.section_number}_clause_{section_state.section_number}_{clause_num}_prompt"
            
            # Section-specific instruction
            instruction = (
                f"Draft Article {section_state.section_number}.{clause_num} ({section_state.section_title}) "
                f"using the provided clean fields. Ensure legal precision and enforceability."
            )
            
            try:
                if PROMPT_BUILDER_AVAILABLE:
                    prompt = prompt_builder.build_clause_prompt(
                        article_number=section_state.section_number,
                        clause_number=f"{section_state.section_number}.{clause_num}",
                        instruction=instruction,
                        context=builder_context,
                        examples=examples[:2]  # Use top 2 most relevant examples
                    )
                else:
                    # Fallback to simple prompt
                    seller = section_fields.get("seller_name", "[SELLER]")
                    buyer = section_fields.get("buyer_name", "[BUYER]")
                    prompt = (
                        f"Draft Article {section_state.section_number}, Clause {section_state.section_number}.{clause_num} "
                        f"for share purchase agreement between {seller} (Seller) and {buyer} (Buyer)."
                    )
                
                section_state.section_prompts[method] = prompt
                logging.info(f"✅ Built prompt for clause {section_state.section_number}.{clause_num}")
                
            except Exception as prompt_err:
                logging.warning(f"Prompt building failed for {section_state.section_number}.{clause_num}: {prompt_err}")
                # Fallback minimal prompt
                seller = section_fields.get("seller_name", "[SELLER]")
                buyer = section_fields.get("buyer_name", "[BUYER]")
                fallback_prompt = (
                    f"Draft Article {section_state.section_number}, Clause {section_state.section_number}.{clause_num} "
                    f"for share purchase agreement between {seller} (Seller) and {buyer} (Buyer)."
                )
                section_state.section_prompts[method] = fallback_prompt
        
        logging.info(f"🎯 Built {len(section_state.section_prompts)} prompts for section {section_state.section_number}")
        
    except Exception as e:
        error_msg = f"Section {section_state.section_number} prompt building failed: {e}"
        section_state.errors.append(error_msg)
        logging.error(error_msg)
    
    return section_state

def generate_section_clauses(section_state: SectionState) -> SectionState:
    """
    Generate clauses for this section only
    """
    try:
        logging.info(f"⚡ Generating clauses for section {section_state.section_number}")
        
        llm = OpenAIService()
        
        for method, prompt in section_state.section_prompts.items():
            try:
                generated_clause = llm.generate_completion(
                    prompt,
                    temperature=0.3,
                    max_tokens=2500
                )
                section_state.section_generated_clauses[method] = generated_clause
                logging.info(f"✅ Generated clause for {method}")
                
            except Exception as gen_err:
                error_msg = f"Clause generation failed for {method}: {gen_err}"
                section_state.errors.append(error_msg)
                logging.error(error_msg)
        
        logging.info(f"🎉 Generated {len(section_state.section_generated_clauses)} clauses for section {section_state.section_number}")
        
    except Exception as e:
        error_msg = f"Section {section_state.section_number} clause generation failed: {e}"
        section_state.errors.append(error_msg)
        logging.error(error_msg)
    
    return section_state

# --- Enhanced Node Functions ---
def load_clause_library_node(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Load the clause library from JSON files
    """
    try:
        logging.info("Loading clause library...")
        state.clause_library = load_clause_library()
        logging.info(f"Loaded clause library with {len(state.clause_library)} articles")
    except Exception as e:
        state.errors.append(f"Clause library loading error: {e}")
        logging.error(f"Failed to load clause library: {e}")
    
    return state

def analyze_loi_with_context(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Enhanced LOI analysis that considers both LOI content and final_data with proper data mapping
    """
    try:
        # Use OptimizedSPAGenerator for basic analysis
        result = OptimizedSPAGenerator().analyze_loi_content(state.loi_data)
        if hasattr(result, "__dataclass_fields__"):
            state.analysis = asdict(result)
        elif isinstance(result, dict):
            state.analysis = result
        else:
            state.analysis = {}
        
        # Enhance analysis with final_data using DataMappingService
        if state.final_data:
            data_mapper = DataMappingService()
            
            # Generate data summary for logging
            data_summary = data_mapper.generate_data_summary(state.final_data)
            logging.info(f"Data mapping summary:\n{data_summary}")
            
            # Create comprehensive SPA context
            spa_context = data_mapper.create_spa_context(state.final_data)
            
            # Enhance analysis with cleaned and structured data
            state.analysis["extracted_fields"] = state.final_data.get("found_fields", {})
            state.analysis["clean_extracted_data"] = spa_context["extracted_data"]
            state.analysis["completion_rate"] = state.final_data.get("completion_rate", 0)
            state.analysis["data_quality"] = spa_context["data_quality"]
            state.analysis["field_availability"] = spa_context["field_availability"]
            state.analysis["transaction_metadata"] = spa_context["transaction_metadata"]
            
            # Create structured transaction metadata with cleaned data
            clean_data = spa_context["extracted_data"]
            state.analysis["structured_transaction_data"] = {
                "seller": clean_data.get("seller_name", ""),
                "buyer": clean_data.get("buyer_name", ""),
                "target_company": clean_data.get("target_company_name", ""),
                "purchase_price": clean_data.get("purchase_price", ""),
                "payment_structure": clean_data.get("payment_structure", ""),
                "closing_date": clean_data.get("closing_date", ""),
                "governing_law": clean_data.get("governing_law", ""),
                "seller_guarantor": clean_data.get("seller_guarantor", ""),
                "buyer_guarantor": clean_data.get("buyer_guarantor", ""),
                "transaction_summary": clean_data.get("transaction_summary", "")
            }
            
            logging.info(f"Enhanced analysis with {len(clean_data)} cleaned data fields")
        
        logging.info("Enhanced LOI analysis with data mapping completed")
        
    except Exception as e:
        state.errors.append(f"Enhanced LOI analysis error: {e}")
        logging.error(f"Enhanced LOI analysis failed: {e}")
    
    return state

def map_relevant_clauses(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Map relevant clauses from the library to each article based on LOI content and final_data
    """
    try:
        if not state.clause_library or not state.final_data:
            logging.warning("Missing clause library or final_data for clause mapping")
            return state
        
        logging.info("Mapping relevant clauses...")
        
        # Map clauses for each article
        for article_name in state.clause_library.keys():
            relevant_clauses = find_relevant_clauses(
                state.final_data, 
                state.clause_library, 
                article_name
            )
            state.clause_mapping[article_name] = relevant_clauses
            logging.info(f"Found {len(relevant_clauses)} relevant clauses for {article_name}")
        
        logging.info("Clause mapping completed")
        
    except Exception as e:
        state.errors.append(f"Clause mapping error: {e}")
        logging.error(f"Clause mapping failed: {e}")
    
    return state

@trace_agent_operation("prompt_builder", "enhanced_prompt_generation")
def build_enhanced_prompts(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Build prompts dynamically (no hardcoded templates) using:
    - Pydantic-based prompt builder
    - Clean structured fields
    - Few-shot example clauses selected via semantic search
    """
    try:
        logging.info("Building dynamic prompts with structured context and semantic examples...")
        
        # Prepare cleaned structured fields for prompt generation
        structured_fields: Dict[str, Any] = {}
        if state.analysis and "clean_extracted_data" in state.analysis:
            structured_fields = state.analysis["clean_extracted_data"]
        elif state.final_data:
            data_mapper = DataMappingService()
            structured_fields = data_mapper.extract_clean_data(state.final_data)
            logging.info("Using DataMappingService.extract_clean_data for structured fields")

        # Transaction context
        transaction_context = (
            state.analysis.get("structured_transaction_data", {}) if state.analysis else {}
        )

        # Create structured context for the prompt builder
        builder_context = StructuredContext(
            loi_analysis=state.analysis or {},
            clean_fields=structured_fields or {},
            transaction_context=transaction_context or {},
            legal_themes=["share purchase", "acquisition", "corporate transaction"],
        )
        
        example_selector = ClauseExampleSelector()
        prompt_builder = PromptBuilder()

        # Define SPA structure (clause indices)
        spa_structure = {
            0: [1, 2],
            1: [1, 2, 3],
            2: [1, 2, 3, 4, 5],
            3: [2],
            4: [1, 2, 3, 4, 5],
            5: [1, 2, 3, 4, 5, 6, 7],
            6: [1, 2, 3, 4, 5],
            7: [1, 2],
            8: [1, 2],
            9: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
            10: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            11: [1, 2],
            12: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            13: [1],
            14: [1, 2, 3, 4, 5],
            15: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
        }

        # Helper to get article title for intent
        try:
            from main import _get_article_title  # type: ignore
        except Exception:
            _get_article_title = lambda n: f"ARTICLE {n}"

        # Build prompts
        for article_num, clause_nums in spa_structure.items():
            article_key = f"article_{article_num}"
            article_title = _get_article_title(article_num) if article_num != 0 else "INTRODUCTION AND RECITALS"
            for clause_num in clause_nums:
                method = f"get_article_{article_num}_clause_{article_num}_{clause_num}_prompt"
                
                # Intent text for selecting examples
                intent_text = (
                    f"Article {article_num} - {article_title}, Clause {article_num}.{clause_num}. "
                    f"Draft for a share purchase agreement using provided clean fields."
                )

                # Select example clauses (semantic + keyword fallback)
                selected_examples_raw = []
                try:
                    if state.clause_library and CLAUSE_SELECTOR_AVAILABLE:
                        selected_examples_raw = example_selector.select_examples(
                            state.clause_library, article_key, intent_text, max_examples=3
                        )
                except Exception as sel_err:
                    logging.warning(f"Example selection failed for {article_key} {clause_num}: {sel_err}")

                # Convert to ExampleClause models
                examples = []
                for c in selected_examples_raw:
                    examples.append(
                        ExampleClause(
                            citation=c.get("source", None),
                            category=c.get("category", None),
                            text=c.get("full_text", "") or ""
                        )
                    )

                # Dynamic instruction per clause
                instruction = (
                    "Draft a precise, enforceable clause aligned to LOI facts and clean fields; "
                    "avoid placeholders; mirror professional SPA style."
                )

                # Build prompt
                try:
                    prompt = prompt_builder.build_clause_prompt(
                        article_number=article_num,
                        clause_number=f"{article_num}.{clause_num}",
                        instruction=instruction,
                        context=builder_context,
                        examples=examples,
                    )
                    state.prompts[method] = prompt
                    logging.info(f"✅ Built dynamic prompt for Article {article_num}.{clause_num}")
                except Exception as build_err:
                    logging.error(
                        f"❌ Dynamic prompt build failed for Article {article_num}.{clause_num}: {build_err}"
                    )
                    # Minimal placeholder with data-aware parties
                    seller = structured_fields.get("seller_name", "[SELLER]")
                    buyer = structured_fields.get("buyer_name", "[BUYER]")
                    placeholder_prompt = (
                        f"Draft Article {article_num}, Clause {article_num}.{clause_num} for transaction between "
                        f"{seller} (Seller) and {buyer} (Buyer)."
                    )
                    state.prompts[method] = placeholder_prompt
        
        logging.info(
            f"Built {len(state.prompts)} dynamic prompts using Pydantic builder and semantic examples"
        )
        
    except Exception as e:
        state.errors.append(f"Enhanced prompt construction error: {e}")
        logging.error(f"Enhanced prompt construction failed: {e}")
    
    return state

@trace_agent_operation("incremental_generator", "section_by_section_generation")
def generate_incremental_context_aware_clauses(state: SPAOrchestrationState, session_id: str, spa_file_md: str, sections_dir: str) -> SPAOrchestrationState:
    """
    Generate clauses incrementally, saving each section as it's completed
    This runs in a separate thread to avoid blocking the main API
    """
    try:
        from services.data_mapping_service import DataMappingService
        import os
        from datetime import datetime
        from pathlib import Path
        
        llm = OpenAIService()
        logging.info("Generating clauses incrementally with real-time section saving...")
        
        # Get structured fields for section generation
        data_mapper = DataMappingService()
        structured_fields = data_mapper.extract_clean_data(state.final_data) if state.final_data else {}
        
        # Initialize main SPA file with header if it doesn't exist
        if not os.path.exists(spa_file_md):
            with open(spa_file_md, "w", encoding="utf-8") as main_file:
                main_file.write("# SHARE PURCHASE AGREEMENT\n\n")
                main_file.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                main_file.write("---\n\n")
        
        # Group prompts by article number for incremental processing
        article_prompts = {}
        for key, prompt in state.prompts.items():
            if "get_article_" in key:
                parts = key.split("_")
                if len(parts) >= 3:
                    try:
                        article_num = int(parts[2])
                        if article_num not in article_prompts:
                            article_prompts[article_num] = []
                        article_prompts[article_num].append((key, prompt))
                    except ValueError:
                        continue
        
        # Update session tracking - import Redis service
        try:
            from redis_service import RedisService
            redis_service = RedisService()
            session = redis_service.get_spa_session(session_id)
            if session:
                session["total_sections"] = len(article_prompts)
                redis_service.set_spa_session(session_id, session)
        except Exception as redis_error:
            logging.warning(f"Redis session update failed: {redis_error}")
        
        # Generate and save each article section incrementally
        for article_num in sorted(article_prompts.keys()):
            try:
                logging.info(f"[{session_id}] Generating section {article_num}/{len(article_prompts)}")
                
                # Generate all clauses for this article
                article_clauses = []
                for key, prompt in article_prompts[article_num]:
                    try:
                        generated_clause = llm.generate_completion(
                            prompt, 
                            temperature=0.3, 
                            max_tokens=2500  # Increased for comprehensive 300-600 word clauses
                        )
                        state.generated_clauses[key] = generated_clause
                        article_clauses.append((key, generated_clause))
                        logging.info(f"Generated clause for {key}")
                    except Exception as e:
                        error_msg = f"Failed to generate clause for {key}: {e}"
                        state.errors.append(error_msg)
                        logging.error(error_msg)
                
                # Save this section immediately after all its clauses are generated
                if article_clauses:
                    from main import _get_article_title, _clean_clause_content
                    
                    article_title = _get_article_title(article_num)
                    section_filename = f"section_{article_num:02d}_{article_title.replace(' ', '_').lower()}.md"
                    section_file_path = os.path.join(sections_dir, section_filename)
                    
                    # Generate section content
                    section_content = f"## ARTICLE {article_num} - {article_title}\n\n"
                    for key, clause_content in article_clauses:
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
                    try:
                        from redis_service import RedisService
                        redis_service = RedisService()
                        session = redis_service.get_spa_session(session_id)
                        if session:
                            sections_completed = session.get("sections_completed", [])
                            sections_completed.append(article_num)
                            session["sections_completed"] = sections_completed
                            
                            total_sections = len(article_prompts)
                            section_progress = int((len(sections_completed) / total_sections) * 30)  # 30% of total progress for sections
                            session["progress"] = 70 + section_progress
                            session["current_step"] = f"Generated section {article_num}: {article_title} ({len(sections_completed)}/{total_sections})"
                            
                            # Add section completion info
                            if "completed_sections" not in session:
                                session["completed_sections"] = {}
                            session["completed_sections"][str(article_num)] = {
                                "title": article_title,
                                "filename": section_filename,
                                "completed_at": datetime.now().isoformat(),
                                "clauses_count": len(article_clauses)
                            }
                            
                            redis_service.set_spa_session(session_id, session)
                    except Exception as session_error:
                        logging.warning(f"Session update failed: {session_error}")
                    
                    logging.info(f"[{session_id}] ✅ Section {article_num} completed and saved: {article_title}")
                
            except Exception as section_error:
                logging.error(f"[{session_id}] ❌ Failed to generate section {article_num}: {str(section_error)}")
                state.errors.append(f"Section {article_num} error: {str(section_error)}")
                continue
        
        # Add final completion footer to main SPA file
        with open(spa_file_md, "a", encoding="utf-8") as main_file:
            main_file.write(f"\n\n---\n\n**Document Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            completed_sections = len([key for key in state.generated_clauses.keys() if "get_article_" in key])
            main_file.write(f"**Total Sections:** {len(article_prompts)}\n")
            main_file.write(f"**Session ID:** {session_id}\n")
        
        logging.info(f"Generated {len(state.generated_clauses)} clauses incrementally across {len(article_prompts)} sections")
        
    except Exception as e:
        state.errors.append(f"Incremental clause generation error: {e}")
        logging.error(f"Incremental clause generation failed: {e}")
    
    return state

@trace_agent_operation("clause_generator", "context_aware_generation")
def generate_context_aware_clauses(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Generate clauses using enhanced prompts with clause library context
    """
    try:
        llm = OpenAIService()
        logging.info("Generating context-aware clauses...")
        
        for key, prompt in state.prompts.items():
            try:
                # Generate clause with higher token limit to accommodate enhanced context
                generated_clause = llm.generate_completion(
                    prompt, 
                    temperature=0.3, 
                    max_tokens=2500  # Increased for comprehensive 300-600 word clauses with clause library context
                )
                state.generated_clauses[key] = generated_clause
                logging.info(f"Generated clause for {key}")
                
            except Exception as e:
                error_msg = f"Failed to generate clause for {key}: {e}"
                state.errors.append(error_msg)
                logging.error(error_msg)
        
        logging.info(f"Generated {len(state.generated_clauses)} context-aware clauses")
        
    except Exception as e:
        state.errors.append(f"Context-aware clause generation error: {e}")
        logging.error(f"Context-aware clause generation failed: {e}")
    
    return state

def validate_enhanced(state: SPAOrchestrationState) -> SPAOrchestrationState:
    """
    Enhanced validation that checks clause consistency with LOI data and library examples
    """
    try:
        validation_results = {
            "status": "completed",
            "total_clauses": len(state.generated_clauses),
            "clauses_with_library_context": len([k for k in state.prompts.keys() 
                                               if "CLAUSE LIBRARY REFERENCE" in state.prompts[k]]),
            "library_articles_used": len(state.clause_mapping),
            "errors": state.errors
        }
        
        # Add basic validation checks
        if state.final_data:
            found_fields = state.final_data.get("found_fields", {})
            validation_results["loi_data_integration"] = {
                "seller_referenced": any("seller" in clause.lower() for clause in state.generated_clauses.values()),
                "buyer_referenced": any("buyer" in clause.lower() for clause in state.generated_clauses.values()),
                "price_referenced": any("price" in clause.lower() or "eur" in clause.lower() 
                                      for clause in state.generated_clauses.values())
            }
        
        state.validation_results = validation_results
        logging.info("Enhanced validation completed")
        
    except Exception as e:
        state.errors.append(f"Enhanced validation error: {e}")
        state.validation_results = {"status": "failed", "error": str(e)}
        logging.error(f"Enhanced validation failed: {e}")
    
    return state

# --- Enhanced Orchestration Function ---
def run_enhanced_spa_orchestration(loi_data: str, final_data: Optional[Dict[str, Any]] = None) -> SPAOrchestrationState:
    """
    Enhanced orchestration that integrates clause library and final_data for context-aware SPA generation
    NOTE: loi_data is kept for backward compatibility but analysis now uses final_data exclusively
    """
    try:
        logging.info("Starting enhanced SPA orchestration using consolidated data...")
        
        # Initialize state with enhanced data
        # NOTE: loi_data kept for backward compatibility but we now use final_data exclusively
        state = SPAOrchestrationState(
            loi_data=loi_data,  # Kept for compatibility, not used for duplicate analysis
            final_data=final_data
        )
        
        # Build enhanced graph
        graph = StateGraph(SPAOrchestrationState)
        
        # Add enhanced nodes
        graph.add_node("load_library", load_clause_library_node)
        graph.add_node("analyze", analyze_loi_with_context)
        graph.add_node("map_clauses", map_relevant_clauses)
        graph.add_node("build_prompts", build_enhanced_prompts)
        graph.add_node("generate", generate_context_aware_clauses)
        graph.add_node("validate", validate_enhanced)
        
        # Define enhanced workflow
        graph.add_edge(START, "load_library")
        graph.add_edge("load_library", "analyze")
        graph.add_edge("analyze", "map_clauses")
        graph.add_edge("map_clauses", "build_prompts")
        graph.add_edge("build_prompts", "generate")
        graph.add_edge("generate", "validate")
        graph.add_edge("validate", END)
        
        # Compile and run
        app = graph.compile()
        result = app.invoke(state)
        
        # Return the final state
        if isinstance(result, dict):
            for k, v in result.items():
                setattr(state, k, v)
            return state
        
        logging.info("Enhanced SPA orchestration completed successfully")
        return result
        
    except Exception as e:
        logging.error(f"Enhanced SPA orchestration failed: {e}")
        # Return state with error for debugging
        error_state = SPAOrchestrationState(loi_data=loi_data, final_data=final_data)
        error_state.errors.append(f"Orchestration failed: {e}")
        return error_state

# --- Backward Compatibility ---
def run_spa_orchestration(loi_data: str) -> SPAOrchestrationState:
    """
    Backward compatibility function - delegates to enhanced orchestration
    """
    return run_enhanced_spa_orchestration(loi_data, None) 

# --- Test Function for Single Section Generation ---
def generate_single_section_test(session_id: str, section_number: int) -> Dict[str, Any]:
    """
    Test function to generate a single section based on session ID and section number.
    Extracts all required information from the session and generates only the specified section.
    
    Args:
        session_id: The session ID to extract information from
        section_number: The article/section number to generate (1-15)
    
    Returns:
        Dict containing the generated section content and metadata
    """
    try:
        from redis_service import RedisService
        from services.data_mapping_service import DataMappingService
        from datetime import datetime
        import os
        from pathlib import Path
        
        logging.info(f"Starting single section generation test for session {session_id}, section {section_number}")
        
        # Validate section number
        if not 1 <= section_number <= 15:
            raise ValueError(f"Section number must be between 1 and 15, got {section_number}")
        
        # Get session data
        redis_service = RedisService()
        session = redis_service.get_sync_flow_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Extract final_data from session
        final_data = session.get("final_data")
        print(f"---------------------final_data---------------------: {final_data}")
        if not final_data:
            raise ValueError(f"No final_data found in session {session_id}")
        
        # Extract LOI content (try different possible locations)
        loi_data = ""
        if "extracted_text" in session:
            loi_data = session["extracted_text"]
            print(f"---------------------loi_data---------------------: {loi_data}")
            
        elif "uploaded_files" in session and session["uploaded_files"]:
            # Try to get LOI content from uploaded files
            file_info = session["uploaded_files"][0]
            if "file_path" in file_info and os.path.exists(file_info["file_path"]):
                try:
                    with open(file_info["file_path"], 'r', encoding='utf-8') as f:
                        loi_data = f.read()
                except:
                    loi_data = "LOI content extraction failed"
        
        if not loi_data:
            loi_data = "Test LOI content for section generation"
        
        logging.info(f"Extracted LOI data length: {len(loi_data)} characters")
        
        # Initialize state with session data
        state = SPAOrchestrationState(
            loi_data=loi_data,
            final_data=final_data
        )
        
        # Run preparation steps
        logging.info("Running preparation steps...")
        state = load_clause_library_node(state)
        state = analyze_loi_with_context(state)
        state = map_relevant_clauses(state)
        state = build_enhanced_prompts(state)
        
        # Get structured fields for section generation
        data_mapper = DataMappingService()
        structured_fields = data_mapper.extract_clean_data(final_data) if final_data else {}
        
        # Define the SPA structure (same as in build_enhanced_prompts) - TESTING MODE
        spa_structure = {
            0: [1, 2],  # Article 0: Introduction and Recitals - clauses 0.1, 0.2
            1: [1, 2, 3],  # Article 1: clauses 1.1, 1.2, 1.3
            # COMMENTED OUT FOR TESTING - UNCOMMENT TO ENABLE FULL SPA GENERATION
            # 2: [1, 2, 3, 4, 5],  # Article 2: clauses 2.1, 2.2, 2.3, 2.4, 2.5
            # 3: [2],  # Article 3: clause 3.2
            # 4: [1, 2, 3, 4, 5],  # Article 4: clauses 4.1, 4.2, 4.3, 4.4, 4.5
            # 5: [1, 2, 3, 4, 5, 6, 7],  # Article 5: clauses 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7
            # 6: [1, 2, 3, 4, 5],  # Article 6: clauses 6.1, 6.2, 6.3, 6.4, 6.5
            # 7: [1, 2],  # Article 7: clauses 7.1, 7.2
            # 8: [1, 2],  # Article 8: clauses 8.1, 8.2
            # 9: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],  # Article 9: extensive clauses
            # 10: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],  # Article 10: extensive clauses
            # 11: [1, 2],  # Article 11: clauses 11.1, 11.2
            # 12: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],  # Article 12: extensive clauses
            # 13: [1],  # Article 13: clause 13.1
            # 14: [1, 2, 3, 4, 5],  # Article 14: clauses 14.1, 14.2, 14.3, 14.4, 14.5
            # 15: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],  # Article 15: extensive clauses
        }
        
        if section_number not in spa_structure:
            raise ValueError(f"Section {section_number} not found in SPA structure")
        
        # Generate only the specified section
        llm = OpenAIService()
        generated_clauses = []
        clause_nums = spa_structure[section_number]
        
        logging.info(f"Generating section {section_number} with {len(clause_nums)} clauses")
        
        for clause_num in clause_nums:
            method = f"get_article_{section_number}_clause_{section_number}_{clause_num}_prompt"
            
            if method in state.prompts:
                try:
                    generated_clause = llm.generate_completion(
                        state.prompts[method], 
                        temperature=0.3, 
                        max_tokens=2500  # Increased for comprehensive clause generation
                    )
                    generated_clauses.append({
                        "method": method,
                        "clause_number": f"{section_number}.{clause_num}",
                        "content": generated_clause,
                        "prompt_used": state.prompts[method]  # Full prompt as used in real orchestration
                    })
                    logging.info(f"✅ Generated clause {section_number}.{clause_num}")
                except Exception as e:
                    error_msg = f"Failed to generate clause {section_number}.{clause_num}: {e}"
                    logging.error(error_msg)
                    generated_clauses.append({
                        "method": method,
                        "clause_number": f"{section_number}.{clause_num}",
                        "content": f"[ERROR] {error_msg}",
                        "error": str(e)
                    })
            else:
                logging.warning(f"⚠️ No prompt found for method: {method}")
                generated_clauses.append({
                    "method": method,
                    "clause_number": f"{section_number}.{clause_num}",
                    "content": f"[MISSING PROMPT] No prompt found for {method}",
                    "error": "Prompt not found"
                })
        
        # Get article title
        try:
            from main import _get_article_title, _clean_clause_content
            article_title = _get_article_title(section_number)
        except:
            article_title = f"ARTICLE {section_number}"
        
        # Create section content
        section_content = f"## ARTICLE {section_number} - {article_title}\n\n"
        for clause_data in generated_clauses:
            if "error" not in clause_data:
                try:
                    cleaned_content = _clean_clause_content(clause_data["content"], structured_fields)
                    section_content += f"{cleaned_content}\n\n"
                except:
                    section_content += f"{clause_data['content']}\n\n"
            else:
                section_content += f"{clause_data['content']}\n\n"
        
        # Create test output directory
        test_output_dir = Path("test_output")
        test_output_dir.mkdir(exist_ok=True)
        
        # Save section to test file
        test_filename = f"test_section_{section_number}_{session_id[:8]}.md"
        test_file_path = test_output_dir / test_filename
        
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(f"# TEST SECTION GENERATION\n\n")
            f.write(f"**Session ID:** {session_id}\n")
            f.write(f"**Section Number:** {section_number}\n")
            f.write(f"**Generated At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Article Title:** {article_title}\n")
            f.write(f"**Clauses Generated:** {len(generated_clauses)}\n\n")
            f.write("---\n\n")
            f.write(section_content)
        
        result = {
            "status": "success",
            "session_id": session_id,
            "section_number": section_number,
            "article_title": article_title,
            "clauses_generated": len(generated_clauses),
            "generated_clauses": generated_clauses,
            "section_content": section_content,
            "test_file_path": str(test_file_path),
            "preparation_steps": {
                "clause_library_loaded": len(state.clause_library) if state.clause_library else 0,
                "relevant_clauses_mapped": len(state.clause_mapping),
                "prompts_built": len(state.prompts),
                "structured_fields_available": len(structured_fields)
            },
            "errors": state.errors,
            "generated_at": datetime.now().isoformat()
        }
        
        logging.info(f"✅ Single section generation test completed for section {section_number}")
        return result
        
    except Exception as e:
        error_result = {
            "status": "error",
            "session_id": session_id,
            "section_number": section_number,
            "error": str(e),
            "generated_at": datetime.now().isoformat()
        }
        logging.error(f"❌ Single section generation test failed: {e}")
        return error_result

# --- Incremental Orchestration Function ---
def run_incremental_spa_orchestration(loi_data: str, final_data: Optional[Dict[str, Any]], session_id: str, spa_file_md: str, sections_dir: str) -> SPAOrchestrationState:
    """
    Incremental orchestration that generates and saves sections one by one
    Designed to run in a separate thread to avoid blocking the main API
    """
    try:
        logging.info("Starting incremental SPA orchestration with real-time section saving...")
        
        # Initialize state with enhanced data
        state = SPAOrchestrationState(
            loi_data=loi_data,
            final_data=final_data
        )
        
        # Run the preparation steps (load library, analyze, map clauses, build prompts)
        state = load_clause_library_node(state)
        state = analyze_loi_with_context(state)
        state = map_relevant_clauses(state)
        state = build_enhanced_prompts(state)
        
        # Use incremental generation instead of batch generation
        state = generate_incremental_context_aware_clauses(state, session_id, spa_file_md, sections_dir)
        
        # Run validation
        state = validate_enhanced(state)
        
        logging.info("Incremental SPA orchestration completed successfully")
        return state
        
    except Exception as e:
        logging.error(f"Incremental SPA orchestration failed: {e}")
        # Return state with error for debugging
        error_state = SPAOrchestrationState(loi_data=loi_data, final_data=final_data)
        error_state.errors.append(f"Incremental orchestration failed: {e}")
        return error_state 

# --- Section-by-Section Orchestration Function (new from graph_builder1.py) ---
def run_section_by_section_spa_orchestration(
    final_data: Dict[str, Any], 
    session_id: str, 
    spa_file_md: str, 
    sections_dir: str
) -> Dict[str, Any]:
    """
    New section-by-section orchestration that processes each section independently:
    - Load ONLY relevant clause library for each section
    - Do ONLY section-specific dynamic extraction
    - Build ONLY section-specific prompts
    - Generate ONLY that section
    - Save and clean up before moving to next section
    """
    try:
        logging.info("🚀 Starting SECTION-BY-SECTION SPA orchestration (memory optimized)")
        
        # Validate we have consolidated data
        validate_consolidated_data(final_data)
        
        # Get section structure
        section_structure = get_section_structure()
        
        # Initialize results tracking
        results = {
            "session_id": session_id,
            "status": "in_progress",
            "total_sections": len(section_structure),
            "completed_sections": [],
            "section_results": {},
            "errors": [],
            "spa_file_md": spa_file_md,
            "sections_dir": sections_dir
        }
        
        # Initialize main SPA file
        from datetime import datetime
        import os
        if not os.path.exists(spa_file_md):
            with open(spa_file_md, "w", encoding="utf-8") as f:
                f.write("# SHARE PURCHASE AGREEMENT\n\n")
                f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("**Section-by-Section Processing**\n\n")
                f.write("---\n\n")
        
        # Update session progress
        try:
            from redis_service import RedisService
            redis_service = RedisService()
            session = redis_service.get_spa_session(session_id)
            if session:
                session["total_sections"] = len(section_structure)
                session["processing_mode"] = "section_by_section"
                redis_service.set_spa_session(session_id, session)
        except Exception as redis_err:
            logging.warning(f"Redis session update failed: {redis_err}")
        
        # Process each section independently
        for section_number in sorted(section_structure.keys()):
            try:
                logging.info(f"🔄 Processing section {section_number}/{len(section_structure)}")
                
                # Get article title
                try:
                    from main import _get_article_title
                    section_title = _get_article_title(section_number) if section_number != 0 else "INTRODUCTION AND RECITALS"
                except:
                    section_title = f"ARTICLE {section_number}"
                
                # Create section state
                section_state = SectionState(
                    section_number=section_number,
                    section_title=section_title,
                    clause_numbers=section_structure[section_number],
                    final_data=final_data
                )
                
                # Process this section completely (load library, extract, prompt, generate)
                section_state = process_single_section(section_state)
                
                # Save this section immediately
                section_success = save_section_immediately(section_state, spa_file_md, sections_dir, session_id)
                
                # Record results
                results["section_results"][str(section_number)] = {
                    "section_number": section_number,
                    "section_title": section_title,
                    "clauses_generated": len(section_state.section_generated_clauses),
                    "clauses_expected": len(section_state.clause_numbers),
                    "errors": section_state.errors,
                    "success": section_success
                }
                
                if section_success:
                    results["completed_sections"].append(section_number)
                    logging.info(f"✅ Section {section_number} completed successfully")
                else:
                    logging.warning(f"⚠️ Section {section_number} completed with issues")
                
                # Update session progress
                try:
                    session = redis_service.get_spa_session(session_id)
                    if session:
                        progress = int((len(results["completed_sections"]) / len(section_structure)) * 90)  # 90% for section generation
                        session["progress"] = 10 + progress  # 10% for initial setup
                        session["current_step"] = f"Completed section {section_number}: {section_title}"
                        session["sections_completed"] = results["completed_sections"]
                        redis_service.set_spa_session(session_id, session)
                except Exception as session_err:
                    logging.warning(f"Session progress update failed: {session_err}")
                
                # Clear section memory (important for memory optimization)
                del section_state
                
            except Exception as section_err:
                error_msg = f"Section {section_number} failed: {str(section_err)}"
                results["errors"].append(error_msg)
                logging.error(error_msg)
                continue
        
        # Finalize results
        results["status"] = "completed"
        successful_sections = len(results["completed_sections"])
        total_sections = len(section_structure)
        
        logging.info(f"🎉 Section-by-section orchestration completed: {successful_sections}/{total_sections} sections")
        
        # Add completion footer
        with open(spa_file_md, "a", encoding="utf-8") as f:
            f.write(f"\n\n---\n\n**Document Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Sections Completed:** {successful_sections}/{total_sections}\n")
            f.write(f"**Processing Mode:** Section-by-Section (Memory Optimized)\n")
            f.write(f"**Session ID:** {session_id}\n")
        
        return results
        
    except Exception as e:
        error_msg = f"Section-by-section orchestration failed: {str(e)}"
        logging.error(error_msg)
        results["status"] = "failed"
        results["errors"].append(error_msg)
        return results

def save_section_immediately(
    section_state: SectionState, 
    spa_file_md: str, 
    sections_dir: str,
    session_id: str
) -> bool:
    """
    Save the generated section immediately to files
    """
    try:
        from main import _clean_clause_content
        import os
        from pathlib import Path
        
        # Ensure sections directory exists
        Path(sections_dir).mkdir(parents=True, exist_ok=True)
        
        # Generate section content
        if section_state.section_number == 0:
            section_content = f"## {section_state.section_title}\n\n"
        else:
            section_content = f"## ARTICLE {section_state.section_number} - {section_state.section_title}\n\n"
        
        # Add generated clauses
        all_fields = section_state.section_analysis.get("all_available_fields", {}) if section_state.section_analysis else {}
        for method, clause_content in section_state.section_generated_clauses.items():
            try:
                cleaned_content = _clean_clause_content(clause_content, all_fields)
                section_content += f"{cleaned_content}\n\n"
            except:
                section_content += f"{clause_content}\n\n"
        
        # Save individual section file
        section_filename = f"section_{section_state.section_number:02d}_{section_state.section_title.replace(' ', '_').lower()}.md"
        section_file_path = os.path.join(sections_dir, section_filename)
        
        with open(section_file_path, "w", encoding="utf-8") as f:
            f.write(section_content)
        
        # Append to main SPA file
        with open(spa_file_md, "a", encoding="utf-8") as f:
            f.write(section_content)
            f.write("---\n\n")
        
        logging.info(f"💾 Saved section {section_state.section_number} to {section_filename}")
        return True
        
    except Exception as e:
        logging.error(f"Failed to save section {section_state.section_number}: {e}")
        return False 