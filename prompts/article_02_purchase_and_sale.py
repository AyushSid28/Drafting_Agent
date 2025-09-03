"""
Article 2 - Purchase and Sale Prompts
Enhanced version with clause library integration and final_data utilization
"""

from typing import Dict, List, Any
from dataclasses import dataclass
from .base_system_prompt_100page import BASE_SYSTEM_PROMPT

@dataclass
class ClauseContext:
    previous_clauses: List[str]
    defined_terms: Dict[str, str]
    legal_themes: List[str]
    cross_references: Dict[str, List[str]]
    transaction_context: Dict[str, Any]

class Article02PurchaseAndSale:
    def get_article_2_clause_2_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.1 - Purchase Price Overview"""
        
        # Extract transaction and financial data
        seller_name = structured_fields.get("seller_name", "[● insert Seller legal name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert Buyer legal name]")
        target_company = structured_fields.get("target_company_name", "[● insert Target Company name]")
        purchase_price = structured_fields.get("purchase_price", "[● insert purchase price]")
        payment_structure = structured_fields.get("payment_structure", "")
        closing_date = structured_fields.get("closing_date", "[● insert closing date]")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in complex share transfer transactions and purchase price mechanics.

**INSTRUCTION:**
Draft Clause 2.1 - PURCHASE PRICE OVERVIEW for Article 2 of the SPA. State the agreed consideration for the Shares, including any adjustments, using actual transaction data.

**TRANSACTION DATA:**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Payment Structure: {payment_structure}
- Closing Date: {closing_date}
- Governing Law: {governing_law}

**REQUIRED ELEMENTS:**
1. Purchase Price Overview
   - State agreed consideration for Shares
   - Reference adjustment mechanisms
   - Specify currency and payment terms

2. Pre-Closing Estimates
   - Seller's obligation to deliver Estimates Statement
   - Required calculations and supporting documents
   - Buyer's review and revision rights

3. Purchase Price Adjustments
   - Adjustment mechanics based on closing financials
   - Payment direction and timing
   - Reference to Adjustment Principles

4. Adjustment Payment Process
   - Payment deadlines and mechanics
   - Bank transfer instructions
   - Valid discharge of obligations

Generate comprehensive purchase price mechanics that establish clear payment obligations and adjustment frameworks.
"""

    def get_article_2_clause_2_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.2 - Post-Closing Statement and True-Up"""

        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in post-closing adjustments and financial true-up mechanisms.

**INSTRUCTION:**
Draft Clause 2.2 - POST-CLOSING STATEMENT AND TRUE-UP for Article 2 of the SPA. Establish the process for post-closing financial adjustments and dispute resolution.

**TRANSACTION CONTEXT:**
{self._format_final_data_context(structured_fields)}

**REQUIRED ELEMENTS:**
1. Post-Closing Statement
   - Buyer's obligation to prepare statement
   - Required calculations and supporting information
   - Submission deadlines

2. Review and Dispute Process
   - Seller's review rights
   - Objection procedures and deadlines
   - Resolution of disputed items

3. Expert Determination
   - Appointment of independent expert
   - Scope of review and timeline
   - Cost allocation
   - Binding nature of decision

4. Final Settlement
   - Payment mechanics for final adjustments
   - Interest calculations if applicable
   - Tax treatment of adjustments

Generate comprehensive post-closing adjustment mechanisms that ensure accurate final purchase price determination.
"""

    def get_article_2_clause_2_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.3 - Share Transfer Mechanics"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in share transfer mechanics and completion procedures.

**INSTRUCTION:**
Draft Clause 2.3 - SHARE TRANSFER MECHANICS for Article 2 of the SPA. Establish the legal framework for transferring ownership of the shares.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**
1. Transfer Agreement
   - Clear statement of transfer obligation
   - Reference to share certificates
   - Rights and benefits attached to shares

2. Transfer Documentation
   - Required transfer instruments
   - Share certificates and registers
   - Corporate authorizations

3. Completion Requirements
   - Simultaneous transfer requirement
   - Pre-emption waivers
   - Third-party consents

4. Legal Effect
   - Timing of ownership transfer
   - Risk and benefit transfer
   - Title warranties

Generate comprehensive share transfer mechanics that ensure legally effective transfer of ownership.
"""

    def get_article_2_clause_2_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.4 - Tax and VAT Treatment"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in tax aspects of share transfers.

**INSTRUCTION:**
Draft Clause 2.4 - TAX AND VAT TREATMENT for Article 2 of the SPA. Establish the tax treatment of the share transfer and purchase price payments.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**
1. VAT Treatment
   - VAT status of transfer
   - Payment or exemption mechanics
   - Required documentation

2. Tax Allocation
   - Treatment of purchase price
   - Responsibility for transfer taxes
   - Tax documentation requirements

3. Withholding Tax
   - Applicability and rates
   - Payment mechanics
   - Required certificates

4. Tax Cooperation
   - Information sharing
   - Filing obligations
   - Mutual assistance

Generate comprehensive tax provisions that ensure proper treatment of the share transfer.
"""

    def get_article_2_clause_2_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.5 - Purchase Price Allocation"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
Senior M&A partner specializing in purchase price allocation and multi-entity transactions.

**INSTRUCTION:**
Draft Clause 2.5 - PURCHASE PRICE ALLOCATION for Article 2 of the SPA. Establish the allocation of purchase price among entities or jurisdictions.

**TRANSACTION CONTEXT:**
{self._format_structured_fields_advanced(structured_fields)}

**REQUIRED ELEMENTS:**
1. Allocation Framework
   - Allocation methodology
   - Entity-level breakdown
   - Jurisdictional considerations

2. Documentation Requirements
   - Required allocation schedules
   - Supporting calculations
   - Tax reporting alignment

3. Adjustment Mechanics
   - Impact on allocations
   - True-up procedures
   - Documentation updates

4. Tax Consistency
   - Filing requirements
   - Mutual cooperation
   - Dispute resolution

Generate comprehensive allocation provisions that ensure proper distribution of purchase price.
"""

    def _format_final_data_context(self, structured_fields: Dict[str, Any]) -> str:
        """Enhanced formatting for final_data context specific to purchase and sale"""
        if not structured_fields:
            return "No final_data provided - use placeholders for all transaction-specific information"
        
        # Check if this looks like final_data structure
        if 'found_fields' in structured_fields:
            final_data = structured_fields
            found_fields = final_data.get('found_fields', {})
            
            formatted = ["**EXTRACTED TRANSACTION DATA:**"]
            
            # Extract key transaction information
            if 'Seller' in found_fields:
                seller_info = found_fields['Seller']
                formatted.append(f"- Seller: {seller_info.get('value', '[● insert seller name]')} (Confidence: {seller_info.get('confidence', 'N/A')})")
            
            if 'Buyer' in found_fields:
                buyer_info = found_fields['Buyer']
                formatted.append(f"- Buyer: {buyer_info.get('value', '[● insert buyer name]')} (Confidence: {buyer_info.get('confidence', 'N/A')})")
            
            if 'Enterprise Value / Price' in found_fields:
                price_info = found_fields['Enterprise Value / Price']
                formatted.append(f"- Purchase Price: {price_info.get('value', '[● insert purchase price]')} (Confidence: {price_info.get('confidence', 'N/A')})")
            
            if 'Transaction Type' in found_fields:
                type_info = found_fields['Transaction Type']
                formatted.append(f"- Transaction Structure: {type_info.get('value', '[● insert transaction type]')} (Confidence: {type_info.get('confidence', 'N/A')})")
            
            if 'Net Debt & Working Capital' in found_fields:
                financial_info = found_fields['Net Debt & Working Capital']
                formatted.append(f"- Financial Terms: {financial_info.get('value', '[● insert financial terms]')} (Confidence: {financial_info.get('confidence', 'N/A')})")
            
            return "\n".join(formatted)
        else:
            # Legacy structured_fields format
            formatted = ["**STRUCTURED FIELDS PROVIDED:**"]
            for key, value in structured_fields.items():
                formatted.append(f"- {key}: {value}")
            return "\n".join(formatted)

    def _format_structured_fields_advanced(self, structured_fields: Dict[str, Any]) -> str:
        """Legacy method maintained for compatibility"""
        return self._format_final_data_context(structured_fields)

    def _format_previous_context(self, context: ClauseContext) -> str:
        """Enhanced formatting for previous context with clause library integration"""
        if not context:
            return "No previous context available"
        
        formatted = []
        
        if context.previous_clauses:
            formatted.append("**PREVIOUS CLAUSES CONTEXT:**")
            for i, clause in enumerate(context.previous_clauses, 1):
                formatted.append(f"{i}. {clause}")
        
        if context.defined_terms:
            formatted.append("\n**ESTABLISHED DEFINED TERMS:**")
            for term, definition in context.defined_terms.items():
                formatted.append(f"- \"{term}\": {definition}")
        
        if context.legal_themes:
            formatted.append("\n**LEGAL THEMES FOR CONSISTENCY:**")
            for theme in context.legal_themes:
                formatted.append(f"- {theme}")
        
        if context.cross_references:
            formatted.append("\n**CROSS-REFERENCE STRUCTURE:**")
            for source, references in context.cross_references.items():
                formatted.append(f"- {source}: {', '.join(references)}")
        
        return "\n".join(formatted) if formatted else "No previous context available" 