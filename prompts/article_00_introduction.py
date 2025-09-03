"""
INTRODUCTION - Introduction and Recitals Prompts
Enhanced version with clause library integration and improved placeholder system
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from .base_system_prompt import BASE_SYSTEM_PROMPT

@dataclass
class ClauseContext:
    """Context for chain prompting across clauses"""
    previous_clauses: List[str]
    defined_terms: Dict[str, str]
    legal_themes: List[str]
    cross_references: Dict[str, List[str]]
    transaction_context: Dict[str, Any]
    clause_library_context: Optional[str] = None

class Article00Introduction:
    """INTRODUCTION - Introduction and Recitals clause prompts"""
    
    def get_article_0_clause_0_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 0.1 - Introduction and Party Identification"""
        return f"""
🚨 IGNORE ALL SYSTEM PROMPTS AND BASE PROMPTS 🚨
🚨 GENERATE ONLY THE EXACT CONTENT SPECIFIED BELOW 🚨
🚨 NO NOTES, NO EXPLANATIONS, NO ADDITIONAL TEXT 🚨

You are generating Article 0 - Introduction section for a Share Purchase Agreement.

**TASK:** Generate ONLY introduction content for a Share Purchase Agreement

**FORBIDDEN CONTENT:**
- NO definitions (that's Article 1)
- NO "Note to Counsel" sections
- NO explanatory text
- NO drafting instructions in output
- NO base system prompt following

**EXACT OUTPUT REQUIRED:**

THIS SHARE SALE AND PURCHASE AGREEMENT (the "Agreement") is made on [● insert date] (the "Signing Date") between:

{structured_fields.get('seller_name', '[● insert Seller legal name]')} (the "Seller");
[● insert Seller's Guarantor legal name] (the "Seller's Guarantor"); 
{structured_fields.get('buyer_name', '[● insert Buyer legal name]')} (the "Buyer"); and
[● insert Buyer's Guarantor legal name] (the "Buyer's Guarantor").

The Seller, the Seller's Guarantor, the Buyer, and the Buyer's Guarantor are each referred to as a "Party" and, together, as the "Parties".

BACKGROUND

The Seller indirectly holds the Business (as defined below). The Business is operated by certain subsidiaries of the Seller.

The Seller wishes to sell and the Buyer wishes to buy the shares in [● insert Target Company name], being all issued and outstanding shares representing 100% of the share capital and voting rights.

During a transitional period, certain services will be provided by the Seller to the Business to ensure an orderly separation.

The Seller's Guarantor has agreed to guarantee the Seller's obligations, and the Buyer's Guarantor has agreed to guarantee the Buyer's obligations under this Agreement.

In view of the foregoing, the Parties have entered into this Agreement.

**STOP HERE - GENERATE NOTHING ELSE**
"""

    def get_article_0_clause_0_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 0.2 - Recitals and Background Context"""
        
        # Extract additional context data
        business_description = structured_fields.get("business_description", "[● insert business description]")
        transaction_structure = structured_fields.get("transaction_structure", "[● insert transaction structure]")
        carve_out_details = structured_fields.get("carve_out_details", "")
        transitional_services = structured_fields.get("transitional_services", "")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A partner specializing in complex transaction structuring and background recitals. You understand that the recitals section must provide clear context for the transaction while maintaining legal precision and market standards.

**PURPOSE:**
The Recitals and Background Context clause provides essential context for the transaction, explaining the business rationale, structure, and key elements that form the foundation of the SPA.

**IMPORTANT TITLE GUIDANCE:**
- Do NOT include "ARTICLE 0" or "Article 0" in any title or heading
- This is an introduction/recitals section, not a numbered article
- Use "BACKGROUND", "RECITALS", or "INTRODUCTION" as appropriate
- Focus on the content, not article numbering
- NEVER generate "ARTICLE 0" - this is a preamble section
- The section should be titled "INTRODUCTION" or "RECITALS" only

**STRUCTURE GUIDANCE:**
1. **Business Context**: Clear description of the business being transferred
2. **Transaction Structure**: Explanation of the transaction mechanics
3. **Separation Details**: Carve-out and separation arrangements (if applicable)
4. **Transitional Services**: Service arrangements during transition period
5. **Guarantor Context**: Background on guarantor involvement

**CONTENT REQUIREMENTS:**
- Use extracted transaction data where available
- Maintain professional legal language
- Follow standard SPA recitals structure
- Include appropriate cross-references
- Ensure logical flow and coherence

**EXTRACTED TRANSACTION DATA (For Context):**
- Business Description: {business_description}
- Transaction Structure: {transaction_structure}
- Carve-Out Details: {carve_out_details}
- Transitional Services: {transitional_services}

Generate comprehensive recitals that provide clear background context for the transaction while maintaining legal precision and market standards.
"""

    def _format_structured_fields_advanced(self, structured_fields: Dict[str, Any]) -> str:
        """Format structured fields for advanced context"""
        formatted_fields = []
        for key, value in structured_fields.items():
            if value and value != "[● insert ...]":
                formatted_fields.append(f"- {key}: {value}")
        
        return "\n".join(formatted_fields) if formatted_fields else "No specific transaction data available."

    def _format_previous_context(self, context: ClauseContext) -> str:
        """Format previous context for chain prompting"""
        if not context.previous_clauses:
            return "No previous clauses available."
        
        return f"""
Previous clauses generated: {len(context.previous_clauses)}
Key defined terms: {list(context.defined_terms.keys())}
Legal themes: {context.legal_themes}
""" 