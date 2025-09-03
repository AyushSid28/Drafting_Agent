"""
Ultra-Detailed SPA Prompts with Clause Library Integration
Enhanced 100-page version with clause library context and final_data utilization
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

# Import all article prompt classes
from prompts.article_00_introduction import Article00Introduction
from prompts.article_01_definitions_100page import Article01Definitions
from prompts.article_02_purchase_and_sale import Article02PurchaseAndSale
from prompts.article_03_conditions import Article03Conditions
from prompts.article_04_representations import Article04ConditionsPrecedent
from prompts.article_05_closing import Article05Closing
from prompts.article_06_warranties import Article06Warranties
from prompts.article_07_guarantor_warranties import Article07GuarantorWarranties
from prompts.article_08_buyer_warranties import Article08BuyerWarranties
from prompts.article_09_carve_out import Article09CarveOut
from prompts.article_10_undertakings import Article10Undertakings
from prompts.article_11_guarantees import Article11Guarantees
from prompts.article_12_compensation import Article12Compensation
from prompts.article_13_tax_covenant import Article13TaxCovenant
from prompts.article_14_payment import Article14Payment
from prompts.article_15_miscellaneous import Article15Miscellaneous

@dataclass
class ClauseContext:
    """Enhanced context for chain prompting with clause library integration"""
    previous_clauses: List[str]
    defined_terms: Dict[str, str]
    legal_themes: List[str]
    cross_references: Dict[str, List[str]]
    transaction_context: Dict[str, Any]
    clause_library_context: Optional[Dict[str, Any]] = None
    final_data_context: Optional[Dict[str, Any]] = None

class UltraDetailedSPAPrompts100Page:
    """
    Enhanced SPA prompt system with clause library integration and final_data utilization
    """
    
    def __init__(self):
        """Initialize with all article prompt handlers"""
        self.article_00 = Article00Introduction()
        self.article_01 = Article01Definitions()
        self.article_02 = Article02PurchaseAndSale()
        self.article_03 = Article03Conditions()
        self.article_04 = Article04ConditionsPrecedent()
        self.article_05 = Article05Closing()
        self.article_06 = Article06Warranties()
        self.article_07 = Article07GuarantorWarranties()
        self.article_08 = Article08BuyerWarranties()
        self.article_09 = Article09CarveOut()
        self.article_10 = Article10Undertakings()
        self.article_11 = Article11Guarantees()
        self.article_12 = Article12Compensation()
        self.article_13 = Article13TaxCovenant()
        self.article_14 = Article14Payment()
        self.article_15 = Article15Miscellaneous()
        
        # Initialize clause library integration
        self.clause_library_context = None
        self.final_data_context = None
        
        logging.info("Enhanced UltraDetailedSPAPrompts100Page initialized with clause library integration")

    def set_clause_library_context(self, clause_mapping: Dict[str, List[Dict[str, Any]]]):
        """Set clause library context for enhanced prompt generation"""
        self.clause_library_context = clause_mapping
        logging.info(f"Clause library context set with {len(clause_mapping)} articles")

    def set_final_data_context(self, final_data: Dict[str, Any]):
        """Set final_data context for enhanced prompt generation"""
        self.final_data_context = final_data
        logging.info("Final data context set for enhanced prompt generation")

    def _enhance_prompt_with_clause_library(self, base_prompt: str, article_number: int) -> str:
        """Enhance base prompt with clause library context, limiting to 2 short examples"""
        if not self.clause_library_context:
            return base_prompt
        
        article_key = f"article_{article_number}"
        relevant_clauses = self.clause_library_context.get(article_key, [])
        
        if not relevant_clauses:
            return base_prompt
        
        # Add clause library context section (limit to 2, truncate text)
        clause_context = "\n\n--- CLAUSE LIBRARY REFERENCE (Top 2 Examples, Truncated) ---\n"
        clause_context += "Here are the most relevant clauses from similar agreements for context (truncated):\n\n"
        
        for idx, clause in enumerate(relevant_clauses[:2]):
            clause_text = clause.get('full_text', 'N/A')
            if len(clause_text) > 350:
                clause_text = clause_text[:350] + '...'
            clause_context += f"**Example {idx + 1} (from {clause.get('spa_source', 'Unknown Agreement')}):**\n"
            clause_context += f"- Category: {clause.get('category', 'N/A')} - {clause.get('sub_category', 'N/A')}\n"
            clause_context += f"- Clause Text: {clause_text}\n"
            if clause.get('keywords'):
                clause_context += f"- Keywords: {', '.join(clause['keywords'])}\n"
            if clause.get('jurisdiction'):
                clause_context += f"- Jurisdiction: {clause.get('jurisdiction')}\n"
            clause_context += "\n"
        clause_context += "**Use these as inspiration, not verbatim. Adapt to the current transaction.**\n"
        clause_context += "--- END CLAUSE LIBRARY REFERENCE ---\n\n"
        return base_prompt + clause_context

    def _enhance_prompt_with_final_data(self, base_prompt: str) -> str:
        """Enhance base prompt with only the most relevant fields from final_data (max 5 fields)"""
        if not self.final_data_context:
            return base_prompt
        found_fields = self.final_data_context.get('found_fields', {})
        # Only include the 5 most relevant fields (by confidence, then by key)
        sorted_fields = sorted(found_fields.items(), key=lambda x: -x[1].get('confidence', 0))[:5]
        final_data_context = "\n\n--- EXTRACTED TRANSACTION DATA (Top 5 Fields) ---\n"
        for field_name, field_data in sorted_fields:
            value = field_data.get('value', '[N/A]')
            confidence = field_data.get('confidence', 'N/A')
            final_data_context += f"- {field_name}: {value} (Confidence: {confidence})\n"
        completion_rate = self.final_data_context.get('completion_rate', None)
        if completion_rate is not None:
            final_data_context += f"- Data Completion Rate: {completion_rate:.1%}\n"
        final_data_context += "--- END EXTRACTED DATA ---\n\n"
        return base_prompt + final_data_context

    def __getattr__(self, method_name: str):
        """
        Dynamic method delegation to individual article classes
        This handles all get_article_X_clause_X_Y_prompt methods automatically
        """
        if method_name.startswith('get_article_') and method_name.endswith('_prompt'):
            # Extract article number from method name
            try:
                # Parse method name: get_article_X_clause_X_Y_prompt
                parts = method_name.split('_')
                if len(parts) >= 4:
                    article_num = int(parts[2])  # get_article_X_clause...
                    
                    # Get the appropriate article instance
                    article_instance = getattr(self, f'article_{article_num:02d}', None)
                    
                    if article_instance and hasattr(article_instance, method_name):
                        def enhanced_method(analysis, structured_fields, context):
                            # Get the base prompt from the individual article class
                            base_prompt = getattr(article_instance, method_name)(analysis, structured_fields, context)
                            
                            # Enhance with clause library context
                            enhanced_prompt = self._enhance_prompt_with_clause_library(base_prompt, article_num)
                            
                            # Enhance with final_data context
                            enhanced_prompt = self._enhance_prompt_with_final_data(enhanced_prompt)
                            
                            return enhanced_prompt
                        
                        return enhanced_method
                    else:
                        logging.warning(f"Method {method_name} not found in article_{article_num:02d}")
                        
            except (ValueError, IndexError) as e:
                logging.warning(f"Could not parse method name {method_name}: {e}")
        
        # Fallback for unknown methods
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{method_name}'")

    def create_enhanced_context(self, previous_clauses: List[str] = None, 
                              defined_terms: Dict[str, str] = None,
                              legal_themes: List[str] = None,
                              cross_references: Dict[str, List[str]] = None,
                              transaction_context: Dict[str, Any] = None) -> ClauseContext:
        """Create enhanced context with clause library and final_data integration"""
        return ClauseContext(
            previous_clauses=previous_clauses or [],
            defined_terms=defined_terms or {},
            legal_themes=legal_themes or [],
            cross_references=cross_references or {},
            transaction_context=transaction_context or {},
            clause_library_context=self.clause_library_context,
            final_data_context=self.final_data_context
        )

    def get_all_enhanced_prompts(self, analysis: Any, structured_fields: Dict[str, Any]) -> Dict[str, str]:
        """Get all enhanced prompts with clause library and final_data integration"""
        context = self.create_enhanced_context()
        
        enhanced_prompts = {}
        
        # Generate all article prompts with enhancements
        prompt_methods = [
            ("get_article_1_clause_1_1_prompt", self.get_article_1_clause_1_1_prompt),
            ("get_article_2_clause_2_1_prompt", self.get_article_2_clause_2_1_prompt),
            ("get_article_3_clause_3_2_prompt", self.get_article_3_clause_3_2_prompt),
            ("get_article_4_clause_4_1_prompt", self.get_article_4_clause_4_1_prompt),
            ("get_article_5_clause_5_1_prompt", self.get_article_5_clause_5_1_prompt),
            ("get_article_6_clause_6_1_prompt", self.get_article_6_clause_6_1_prompt),
            ("get_article_7_clause_7_1_prompt", self.get_article_7_clause_7_1_prompt),
            ("get_article_8_clause_8_1_prompt", self.get_article_8_clause_8_1_prompt),
            ("get_article_9_clause_9_1_prompt", self.get_article_9_clause_9_1_prompt),
            ("get_article_10_clause_10_1_prompt", self.get_article_10_clause_10_1_prompt),
            ("get_article_11_clause_11_1_prompt", self.get_article_11_clause_11_1_prompt),
            ("get_article_12_clause_12_1_prompt", self.get_article_12_clause_12_1_prompt),
            ("get_article_13_clause_13_1_prompt", self.get_article_13_clause_13_1_prompt),
            ("get_article_14_clause_14_1_prompt", self.get_article_14_clause_14_1_prompt),
            ("get_article_15_clause_15_1_prompt", self.get_article_15_clause_15_1_prompt),
        ]
        
        for method_name, method in prompt_methods:
            try:
                enhanced_prompts[method_name] = method(analysis, structured_fields, context)
                logging.info(f"Generated enhanced prompt for {method_name}")
            except Exception as e:
                logging.error(f"Error generating enhanced prompt for {method_name}: {e}")
                # Fallback to basic prompt if enhancement fails
                enhanced_prompts[method_name] = f"Error generating enhanced prompt: {e}"
        
        return enhanced_prompts 