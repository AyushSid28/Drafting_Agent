"""
Article 5 - Closing
Prompts for SPA closing clauses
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

class Article05Closing:
    def get_article_5_clause_5_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.1 - Closing Date and Place"""
        
        # Extract relevant transaction data
        seller_name = structured_fields.get("seller_name", "[● insert seller name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert buyer name]")
        closing_date = structured_fields.get("closing_date", "[● insert closing date]")
        long_stop_date = structured_fields.get("long_stop_date", "[● insert long stop date]")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in closing mechanics and timing requirements.

**INSTRUCTION:**
Draft Clause 5.1 - CLOSING DATE AND PLACE for Article 5 of the SPA. Establish when and how closing will occur.

**TRANSACTION DATA:**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Closing Date: {closing_date}
- Long Stop Date: {long_stop_date}

**REQUIRED ELEMENTS:**

1. Closing Date
   - Last Business Day of month when conditions met
   - Alternative date by written agreement
   - Deferral mechanism if documents not ready
   - Business Day adjustments

2. Closing Place
   - Electronic/virtual closing
   - Document exchange process
   - Signature requirements
   - Time zone specifications

3. Deferral Mechanics
   - Trigger events
   - Notice requirements
   - New date calculation
   - Party rights

Generate comprehensive closing date and place provisions that establish clear timing and logistics.
"""

    def get_article_5_clause_5_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.2 - Closing Memorandum"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in closing documentation requirements.

**INSTRUCTION:**
Draft Clause 5.2 - CLOSING MEMORANDUM for Article 5 of the SPA. Establish requirements for documenting closing actions.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Memorandum Preparation
   - Joint preparation requirement
   - Form and content standards
   - Timing for preparation
   - Party cooperation

2. Required Content
   - Actions taken
   - Documents exchanged
   - Payments made
   - Confirmations received

3. Execution Requirements
   - Signing authority
   - Timing of signature
   - Copies and originals
   - Distribution

Generate comprehensive closing memorandum provisions that establish clear documentation requirements.
"""

    def get_article_5_clause_5_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.3 - Buyer's Closing Obligations"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in buyer closing obligations.

**INSTRUCTION:**
Draft Clause 5.3 - BUYER'S CLOSING OBLIGATIONS for Article 5 of the SPA. Establish what the buyer must deliver at closing.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Regulatory Evidence
   - Approval confirmations
   - Clearance documents
   - Authority notifications
   - Compliance certificates

2. Purchase Price
   - Payment method
   - Bank details
   - Timing
   - Currency

3. Ancillary Agreements
   - Required documents
   - Execution copies
   - Party signatories
   - Delivery method

4. Debt Arrangements
   - Repayment evidence
   - Release documents
   - Bank confirmations
   - Payment instructions

Generate comprehensive buyer obligations that establish clear delivery requirements.
"""

    def get_article_5_clause_5_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.4 - Seller's Closing Obligations"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in seller closing obligations.

**INSTRUCTION:**
Draft Clause 5.4 - SELLER'S CLOSING OBLIGATIONS for Article 5 of the SPA. Establish what the seller must deliver at closing.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Share Transfer
   - Transfer instruments
   - Share certificates
   - Register updates
   - Board approvals

2. Corporate Documents
   - Director resignations
   - Power of attorney
   - Board minutes
   - Company seals

3. Ancillary Agreements
   - Required documents
   - Execution copies
   - Party signatories
   - Delivery method

4. Completion Evidence
   - Condition satisfaction
   - Authority approvals
   - Third party consents
   - Release documents

Generate comprehensive seller obligations that establish clear delivery requirements.
"""

    def get_article_5_clause_5_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.5 - Post-Closing Actions"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in post-closing requirements.

**INSTRUCTION:**
Draft Clause 5.5 - POST-CLOSING ACTIONS for Article 5 of the SPA. Establish required actions after closing.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Filings
   - Company registrar
   - Regulatory bodies
   - Tax authorities
   - Stock exchange

2. Notifications
   - Stakeholders
   - Customers
   - Suppliers
   - Employees

3. Registrations
   - Share transfers
   - Property titles
   - IP rights
   - Licenses

4. Timing
   - Deadlines
   - Sequence
   - Dependencies
   - Confirmations

Generate comprehensive post-closing provisions that establish clear action requirements.
"""

    def get_article_5_clause_5_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.6 - Closing Interdependence"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in closing mechanics.

**INSTRUCTION:**
Draft Clause 5.6 - CLOSING INTERDEPENDENCE for Article 5 of the SPA. Establish how closing actions relate to each other.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**

1. Simultaneity
   - All actions simultaneous
   - No partial closing
   - Timing coordination
   - Confirmation process

2. Dependencies
   - Required sequence
   - Critical paths
   - Contingencies
   - Alternatives

3. Failure Impact
   - No closing effect
   - Party rights
   - Remedies
   - Next steps

4. Exceptions
   - Waiver rights
   - Required consent
   - Documentation
   - Limitations

Generate comprehensive interdependence provisions that establish clear relationships between closing actions.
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