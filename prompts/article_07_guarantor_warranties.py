"""
Article 7 - Warranties of the Seller's Guarantor and the Buyer's Guarantor Prompts
Ultra-detailed prompts for SPA guarantor warranty clauses with chain prompting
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

class Article07GuarantorWarranties:
    """Article 7 - Guarantor Warranty clause prompts"""

    def get_article_7_clause_7_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 7.1 - Warranties of the Seller's Guarantor"""

        # Extract guarantor and seller data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        seller_guarantor = structured_fields.get("seller_guarantor", "[SELLER_GUARANTOR]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        closing_date = structured_fields.get("closing_date", "[CLOSING_DATE]")

        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior transactional M&A counsel acting for a global law firm with extensive experience in cross-border M&A transactions and guarantor warranty frameworks. You specialize in drafting comprehensive guarantor warranties that ensure enforceability across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 7.1 - WARRANTIES OF THE SELLER'S GUARANTOR for Article 7 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Seller's Guarantor: {seller_guarantor}
- Target Company: {target_company}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}
- Closing Date: {closing_date}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific seller's guarantor "{seller_guarantor}" in all warranty statements
2. Apply to guarantee of "{seller_name}" obligations in sale of "{target_company}"
3. Reference transaction with "{buyer_name}" as the buyer
4. Apply "{governing_law}" to guarantor warranty framework
5. Structure warranties appropriate for this {transaction_type}

**SELLER'S GUARANTOR WARRANTIES WITH EXTRACTED DATA:**
- Guarantor Entity: {seller_guarantor} warrants and represents
- Guaranteed Party: Obligations of {seller_name} in sale of {target_company}
- Transaction Counterparty: Sale to {buyer_name}
- Legal Framework: Warranties under {governing_law}
- Transaction Type: {transaction_type} guarantor obligations
- Temporal Coverage: From signing date through {closing_date}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all guarantor warranty aspects
8. Include specific authority and compliance frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **GUARANTOR FRAMEWORKS**: Use established guarantor warranty patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **COMPLIANCE STRUCTURES**: Use proven compliance and authority frameworks from clause library
- **CROSS-BORDER PATTERNS**: Apply international guarantor requirement patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Legal Incorporation**: Confirm valid incorporation and corporate existence
2. **Authority and Capacity**: Establish authority to execute SPA and Transaction Documents
3. **No Breach Analysis**: Address absence of breaches of applicable law, constitutional documents, and contracts
4. **Consent Requirements**: Confirm no undisclosed governmental or regulatory consents required
5. **Insolvency Status**: Address solvency and absence of insolvency proceedings
6. **Temporal Coverage**: Frame clause to cover both Signing Date and Closing Date
7. **Cross-Border Enforceability**: Ensure enforceability across multiple jurisdictions
8. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Corporate Status:**
- Legal incorporation and valid existence of the Seller's Guarantor
- Corporate status and good standing in jurisdiction of incorporation
- Compliance with corporate governance requirements

**Authority and Capacity:**
- Authority and capacity to execute the SPA and related Transaction Documents
- Power and capacity to perform obligations under the agreement
- Proper corporate authorization and approvals

**Compliance Framework:**
- No breach of applicable law
- No breach of Articles of Association or other constitutional documents
- No breach of any contract or instrument to which the Guarantor is a party

**Consent Requirements:**
- No regulatory or governmental consents required to carry out obligations
- Exception for consents disclosed in the SPA
- All necessary consents obtained or not required

**Insolvency Status:**
- Guarantor is not insolvent
- No formal or informal insolvency proceedings
- No winding-up, administration, or similar proceedings
- No assignments to creditors

**Temporal Coverage:**
- Warranties apply as of Signing Date
- Warranties apply as of Closing Date
- Continuous compliance throughout transaction period

Generate comprehensive guarantor warranties that establish precise legal framework for Seller's Guarantor obligations.
"""

    def get_article_7_clause_7_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 7.2 - Warranties of the Buyer's Guarantor"""

        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel at a global law firm with extensive experience in buyer-side guarantor warranties and cross-border transaction structures. You specialize in drafting comprehensive buyer guarantor warranties that ensure enforceability and compliance across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 7.2 - WARRANTIES OF THE BUYER'S GUARANTOR for Article 7 of the Sales Purchase Agreement. This clause must establish comprehensive warranties made by the Buyer's Guarantor covering incorporation, authority, capacity, and compliance with applicable laws and constitutional documents.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with buyer guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Buyer Guarantor Framework: Cross-border buyer guarantor warranty and compliance requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Incorporation and Existence**: Confirm incorporation and valid corporate existence
2. **Authority and Capacity**: Establish authority and legal capacity to execute SPA and Transaction Documents
3. **Execution Compliance**: Address compliance with applicable law and constitutional documents
4. **Consent Requirements**: Confirm no additional governmental consents required
5. **Insolvency Status**: Address absence of insolvency, assignments, and restructuring procedures
6. **International Standards**: Draft in style of international M&A agreements
7. **Formal Legal Tone**: Use formal legal language and structure
8. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Corporate Status:**
- Incorporation and valid corporate existence
- Corporate status and good standing
- Compliance with corporate governance requirements

**Authority and Capacity:**
- Authority and legal capacity to execute the SPA and related Transaction Documents
- Power and capacity to perform obligations under the agreement
- Proper corporate authorization and approvals

**Execution and Performance Compliance:**
- Execution and performance will not breach applicable law
- No breach of articles, contracts, or constitutional documents
- Compliance with all legal and regulatory requirements

**Consent Requirements:**
- No additional governmental consents required
- Exception for consents stated in the SPA
- All necessary consents obtained or not required

**Insolvency and Proceedings:**
- Buyer's Guarantor is not insolvent
- No assignments of assets to creditors
- No restructuring or winding-up procedures
- No formal or informal insolvency proceedings

**International Standards:**
- Draft in style of international M&A agreements
- Use formal legal tone and structure
- Ensure cross-border enforceability
- Reference defined terms consistently

Generate comprehensive buyer guarantor warranties that establish precise legal framework for Buyer's Guarantor obligations.
"""

    def _format_structured_fields_advanced(self, structured_fields: Dict[str, Any]) -> str:
        """Format structured fields for advanced prompt context"""
        if not structured_fields:
            return "No structured fields provided"
        
        formatted = []
        for key, value in structured_fields.items():
            if isinstance(value, dict):
                formatted.append(f"{key}: {value}")
            else:
                formatted.append(f"{key}: {value}")
        
        return "\n".join(formatted)

    def _format_previous_context(self, context: ClauseContext) -> str:
        """Format previous context for chain prompting"""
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