"""
Article 8 - Warranties of the Buyer Prompts
Ultra-detailed prompts for SPA buyer warranty clauses with chain prompting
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

class Article08BuyerWarranties:
    """Article 8 - Buyer Warranty clause prompts"""

    def get_article_8_clause_8_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 8.1 - Authority"""

        # Extract buyer and transaction data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        buyer_address = structured_fields.get("buyer_address", "[BUYER_ADDRESS]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        purchase_price = structured_fields.get("purchase_price", "[PURCHASE_PRICE]")

        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel at a global law firm with extensive experience in buyer warranty frameworks and cross-border transaction structures. You specialize in drafting comprehensive buyer authority warranties that ensure enforceability and compliance across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 8.1 - AUTHORITY for Article 8 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Buyer Address: {buyer_address}
- Target Company: {target_company}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}
- Purchase Price: {purchase_price}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific buyer "{buyer_name}" in all warranty statements
2. Apply to acquisition of "{target_company}" from "{seller_name}"
3. Reference buyer's jurisdiction and address: "{buyer_address}"
4. Apply "{governing_law}" to buyer authority and capacity requirements
5. Structure warranties appropriate for this {transaction_type}

**BUYER AUTHORITY WARRANTIES WITH EXTRACTED DATA:**
- Entity Reference: {buyer_name} warrants its authority and capacity
- Transaction Scope: Acquisition of {target_company} from {seller_name}
- Purchase Price: Authority to pay {purchase_price}
- Legal Framework: Warranties under {governing_law}
- Corporate Status: {buyer_name} is duly organized and existing under {governing_law}
- Address Reference: With registered address at {buyer_address}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all buyer warranty aspects
8. Include specific authority and financial capacity frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **BUYER WARRANTY FRAMEWORKS**: Use established buyer warranty patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **AUTHORITY STRUCTURES**: Use proven authority and capacity frameworks from clause library
- **FINANCING PATTERNS**: Apply financing and payment capability patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Incorporation and Existence**: Confirm Buyer's incorporation and valid legal existence
2. **Authority and Capacity**: Establish authority, power, and capacity to sign and perform
3. **Execution Compliance**: Address compliance with applicable law and constitutional documents
4. **Consent Requirements**: Confirm no additional approvals, consents, filings, or registrations required
5. **Insolvency Status**: Address solvency and absence of insolvency proceedings
6. **Neutral Style**: Use neutral, precise M&A drafting style
7. **International Standards**: Align with private equity or international counsel standards
8. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Corporate Status:**
- Buyer's incorporation and valid legal existence
- Corporate status and good standing in jurisdiction of incorporation
- Compliance with corporate governance requirements

**Authority and Capacity:**
- Authority, power, and capacity to sign and perform the Agreement and Transaction Documents
- Power and capacity to perform obligations under the agreement
- Proper corporate authorization and approvals

**Execution and Performance Compliance:**
- Execution and performance will not breach applicable law
- No breach of Buyer's Articles or other constitutional documents
- Compliance with all legal and regulatory requirements

**Consent and Approval Requirements:**
- No additional approval, consent, filing, or registration required
- Exception for approvals, consents, filings, or registrations listed in the SPA
- All necessary consents obtained or not required

**Insolvency and Solvency:**
- Buyer is not subject to insolvency proceedings
- No petitions, restructuring, or assignments
- Buyer is legally solvent
- No winding-up or external administration proceedings

**Drafting Standards:**
- Use neutral, precise M&A drafting style
- Align with private equity or international counsel standards
- Reference defined terms consistently
- Ensure cross-border enforceability

Generate comprehensive buyer authority warranties that establish precise legal framework for Buyer obligations.
"""

    def get_article_8_clause_8_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 8.2 - Financing"""

        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A counsel at a global law firm with extensive experience in financing warranties and transaction funding structures. You specialize in drafting comprehensive financing warranties that ensure buyer financial capability and transaction completion.

**INSTRUCTION:**
Draft Clause 8.2 - FINANCING for Article 8 of the Sales Purchase Agreement. This clause must establish comprehensive warranties affirming the Buyer's financial capability to complete the transaction through secured financing or internal funds.

**CONTEXT:**

- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Financing Framework: Cross-border financing warranty and funding requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Financial Capability**: Affirm Buyer's financial capability to complete the transaction
2. **Financing Sources**: Address secured third-party financing or internal funds
3. **Fund Adequacy**: Confirm funds adequate to cover all payments and obligations
4. **Coverage Requirements**: Address purchase consideration, adjustments, and other payments
5. **Unconditional Nature**: Confirm financing is unconditional and available
6. **Decisive Language**: Use decisive and enforceable legal wording
7. **Neutral Style**: Use neutral, precise, M&A-grade drafting
8. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Financial Capability:**
- Buyer has secured sufficient, unconditional third-party financing, or
- Buyer has available internal funds
- Funds adequate to cover all payments and obligations required for Closing

**Financing Sources:**
- Secured third-party financing (unconditional)
- Available internal funds
- Combination of financing sources as appropriate

**Payment Coverage:**
- Purchase consideration
- Any adjustments required under the SPA
- Any other payments required under the SPA or Transaction Documents
- All transaction-related obligations

**Financing Characteristics:**
- Financing is unconditional and available
- No material conditions precedent to funding
- Funds are legally available and accessible
- No restrictions on use of funds for transaction

**Drafting Standards:**
- Use decisive and enforceable legal wording
- Neutral, precise, M&A-grade drafting style
- Reference defined terms consistently
- Do not include specific amounts or bank details
- Focus on legal capability rather than specific terms

**Temporal Coverage:**
- Applies as of the Signing Date
- Applies as of the Closing Date
- Continuous financial capability throughout transaction period

Generate comprehensive financing warranties that establish precise legal framework for Buyer financial capability.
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