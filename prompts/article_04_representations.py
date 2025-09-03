"""
Article 4 - Conditions Precedent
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

class Article04ConditionsPrecedent:
    def get_article_4_clause_4_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.1 - General Conditions Precedent"""
        
        # Extract relevant transaction data
        seller_name = structured_fields.get("seller_name", "[● insert seller name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert buyer name]")
        target_company = structured_fields.get("target_company_name", "[● insert target company]")
        regulatory_approvals = structured_fields.get("regulatory_approvals", "")
        closing_date = structured_fields.get("closing_date", "[● insert closing date]")
        long_stop_date = structured_fields.get("long_stop_date", "[● insert long stop date]")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in conditions precedent and regulatory requirements for complex transactions.

**INSTRUCTION:**
Draft Clause 4.1 - CONDITIONS PRECEDENT for Article 4 of the SPA. Establish the conditions that must be satisfied before the parties are obligated to close the transaction.

**TRANSACTION DATA:**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Regulatory Approvals: {regulatory_approvals}
- Closing Date: {closing_date}
- Long Stop Date: {long_stop_date}
- Governing Law: {governing_law}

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

Generate comprehensive conditions precedent that establish clear requirements for transaction closing.
"""

    def get_article_4_clause_4_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.2 - Regulatory Approval"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in regulatory approvals and FDI requirements.

**INSTRUCTION:**
Draft Clause 4.2 - REGULATORY APPROVAL for Article 4 of the SPA. Establish the process and responsibilities for obtaining required regulatory approvals.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Buyer's Obligations
   - Preparing/submitting filings
   - Responding to inquiries
   - Agreeing to undertakings/conditions
   - Keeping Seller informed

2. Seller's Obligations
   - Providing assistance
   - Information sharing
   - Supporting filings/meetings
   - Maintaining confidentiality

3. Cost Allocation
   - Filing fees
   - Professional advisors
   - Other expenses

4. Information Protection
   - Confidential information
   - Redaction rights
   - Sensitive data handling

Generate comprehensive regulatory approval provisions that establish clear responsibilities and procedures.
"""

    def get_article_4_clause_4_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.3 - Consultation Condition"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in employee consultation requirements.

**INSTRUCTION:**
Draft Clause 4.3 - CONSULTATION CONDITION for Article 4 of the SPA. Establish the requirements and process for employee/works council consultations.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Consultation Requirements
   - Works council process
   - Union consultations
   - Employee representatives
   - Legal requirements

2. Completion Criteria
   - Deemed satisfaction
   - Time periods
   - Documentation
   - Legal compliance

3. Cost Allocation
   - Seller's responsibilities
   - Expense categories
   - Payment terms

4. Process Management
   - Timeline requirements
   - Status updates
   - Documentation
   - Completion evidence

Generate comprehensive consultation provisions that establish clear process requirements.
"""

    def get_article_4_clause_4_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.4 - Step Plan Requirements"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in transaction step plans and operational requirements.

**INSTRUCTION:**
Draft Clause 4.4 - STEP PLAN REQUIREMENTS for Article 4 of the SPA. Establish the requirements for completing pre-closing operational actions.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Required Actions
   - ERP separation
   - System readiness
   - Operational steps
   - Documentation

2. Timeline Requirements
   - Completion deadlines
   - Key milestones
   - Progress tracking
   - Status reporting

3. Cost Management
   - Responsibility allocation
   - Budget constraints
   - Payment terms
   - Expense categories

4. Completion Evidence
   - Required documentation
   - Sign-off process
   - Verification steps
   - Quality standards

Generate comprehensive step plan requirements that establish clear operational objectives.
"""

    def get_article_4_clause_4_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.5 - Termination"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in termination provisions and failure of conditions.

**INSTRUCTION:**
Draft Clause 4.5 - TERMINATION for Article 4 of the SPA. Establish the rights and process for termination due to non-satisfaction of conditions precedent.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Termination Rights
   - Long Stop Date failure
   - Notice requirements
   - Party rights
   - Exceptions

2. Process Requirements
   - Notice format
   - Timing requirements
   - Documentation
   - Effect of notice

3. Breach Limitations
   - Party fault
   - Remedies
   - Exceptions
   - Rights preservation

4. Post-Termination
   - Effect on rights
   - Surviving provisions
   - Return of information
   - Cost allocation

Generate comprehensive termination provisions that establish clear rights and procedures.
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