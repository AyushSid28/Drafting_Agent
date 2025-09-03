"""
Article 3 - Conditions Prompts
Comprehensive prompts for SPA conditions precedent clauses
"""

from typing import Dict, List, Any
from dataclasses import dataclass
from .base_system_prompt import BASE_SYSTEM_PROMPT

@dataclass
class ClauseContext:
    previous_clauses: List[str]
    defined_terms: Dict[str, str]
    legal_themes: List[str]
    cross_references: Dict[str, List[str]]
    transaction_context: Dict[str, Any]

class Article03Conditions:
    def get_article_3_clause_3_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 3.2 - Conditions Precedent"""
        
        # Extract relevant transaction data
        seller_name = structured_fields.get("seller_name", "[● insert seller name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert buyer name]")
        target_company = structured_fields.get("target_company_name", "[● insert target company]")
        closing_date = structured_fields.get("closing_date", "[● insert closing date]")
        long_stop_date = structured_fields.get("long_stop_date", "[● insert long stop date]")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        regulatory_approvals = structured_fields.get("regulatory_approvals", "")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in conditions precedent and regulatory requirements for complex transactions.

**INSTRUCTION:**
Draft Clause 3.2 - CONDITIONS PRECEDENT for Article 3 of the SPA. Establish the conditions that must be satisfied before the parties are obligated to close the transaction.

**TRANSACTION DATA:**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Closing Date: {closing_date}
- Long Stop Date: {long_stop_date}
- Governing Law: {governing_law}
- Regulatory Approvals: {regulatory_approvals}

**REQUIRED ELEMENTS:**

1. Introductory Statement
   - Parties' obligations subject to satisfaction/waiver of conditions
   - Reference to Closing Date and Long Stop Date
   - Clear statement of conditionality

2. Conditions Precedent
   - Regulatory/FDI Authority approvals
   - Employee/works council consultations
   - Carve-out or step plan completion
   - Transitional arrangements readiness
   - Other deal-specific conditions

3. Notification Requirements
   - Obligation to notify satisfaction
   - Obligation to notify impossibility
   - Timing for notifications
   - Form and delivery of notices

4. Regulatory Process
   - Buyer's filing obligations
   - Seller's cooperation duties
   - Cost allocation
   - Information sharing rules
   - Confidentiality protections

5. Employee Consultations
   - Consultation requirements
   - Completion criteria
   - Cost allocation
   - Timing considerations

6. Termination Rights
   - Long Stop Date mechanics
   - Notice requirements
   - Exceptions for breach
   - Effect of termination

Generate comprehensive conditions precedent that establish clear requirements for transaction closing.
"""

    def _format_structured_fields_advanced(self, structured_fields: Dict[str, Any]) -> str:
        if not structured_fields:
            return "No structured fields provided"
        formatted = []
        for key, value in structured_fields.items():
            formatted.append(f"{key}: {value}")
        return "\n".join(formatted)

    def _format_previous_context(self, context: ClauseContext) -> str:
        if not context:
            return "No previous context available"
        formatted = []
        if context.previous_clauses:
            formatted.append("PREVIOUS CLAUSES:")
            for i, clause in enumerate(context.previous_clauses, 1):
                formatted.append(f"{i}. {clause}")
        if context.defined_terms:
            formatted.append("\nDEFINED TERMS:")
            for term, definition in context.defined_terms.items():
                formatted.append(f"- {term}: {definition}")
        if context.legal_themes:
            formatted.append("\nLEGAL THEMES:")
            for theme in context.legal_themes:
                formatted.append(f"- {theme}")
        if context.cross_references:
            formatted.append("\nCROSS-REFERENCES:")
            for source, references in context.cross_references.items():
                formatted.append(f"- {source}: {', '.join(references)}")
        return "\n".join(formatted) if formatted else "No previous context available" 