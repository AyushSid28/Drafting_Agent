"""
Article 11 - Guarantees Prompts
Ultra-detailed prompts for SPA guarantees clauses with chain prompting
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

class Article11Guarantees:
    def get_article_11_clause_11_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 11.1 - Guarantee of the Seller's Guarantor"""
        
        # Extract guarantee and party data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        seller_guarantor = structured_fields.get("seller_guarantor", "[SELLER_GUARANTOR]")
        buyer_guarantor = structured_fields.get("buyer_guarantor", "")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        purchase_price = structured_fields.get("purchase_price", "[PURCHASE_PRICE]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A legal counsel drafting Section 11.1 ("Guarantee of the Seller's Guarantor") for a cross-border Share Purchase Agreement. You have extensive experience in drafting comprehensive secondary obligor (enkel borgen) guarantees that ensure robust protection for buyers in complex transactions.

**INSTRUCTION:**
Draft Clause 11.1 - GUARANTEE OF THE SELLER'S GUARANTOR for Article 11 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Seller's Guarantor: {seller_guarantor}
- Buyer's Guarantor: {buyer_guarantor if buyer_guarantor else "Not specified"}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific seller's guarantor "{seller_guarantor}" as the guaranteeing party
2. Apply guarantee to obligations of "{seller_name}" in sale of "{target_company}"
3. Protect "{buyer_name}" as the beneficiary of the guarantee
4. Cap liability at actual purchase price "{purchase_price}"
5. Apply "{governing_law}" to guarantee enforceability

**SELLER'S GUARANTOR GUARANTEE WITH EXTRACTED DATA:**
- Guarantor: {seller_guarantor} provides comprehensive guarantee
- Primary Obligor: {seller_name} in sale of {target_company}
- Beneficiary: {buyer_name} as the buyer
- Transaction Value: Guarantee related to {purchase_price} transaction
- Liability Cap: Maximum liability of {purchase_price}
- Legal Framework: Guarantee governed by {governing_law}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all guarantee and security aspects
8. Include specific guarantee structure and enforcement frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **GUARANTEE FRAMEWORKS**: Use established guarantee and security patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **ENFORCEMENT STRUCTURES**: Use proven guarantee enforcement frameworks from clause library
- **SECURITY PATTERNS**: Apply security and guarantee mechanism patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Secondary Obligor**: Establish Seller's Guarantor as secondary obligor (enkel borgen)
2. **Guarantee Scope**: Cover all Seller's obligations, commitments, undertakings, indemnities, and warranties
3. **Continuing Nature**: Ensure guarantee remains in effect as long as Seller is liable
4. **Liability Cap**: Cap aggregate liability at Purchase Price
5. **Enforcement**: Address enforcement against Guarantor after Seller default
6. **Security Independence**: Ensure guarantee is additional to other security
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Guarantee Framework:**
- The Seller's Guarantor must guarantee, as secondary obligor (enkel borgen), all the Seller's obligations, commitments, undertakings, indemnities, and warranties under or pursuant to the SPA ("Seller's Guaranteed Obligations")
- Clear guarantee scope and secondary obligor nature
- Integration with overall guarantee framework

**Continuing Effect:**
- Guarantee to remain in effect as long as Seller is liable under the SPA
- Including if the Seller is dissolved, reorganized, or subject to insolvency
- Guarantor's guarantee is continuing
- Covers the ultimate balance owed (not extinguished by intermediate payments)

**Liability Limitations:**
- Aggregate liability of {getattr(analysis, 'seller_guarantor_name', '[SELLER_GUARANTOR_NAME]')} is capped at {getattr(analysis, 'purchase_price', '[PURCHASE_PRICE]')}
- Cannot exceed that cap in any event
- Clear liability calculation and documentation requirements
- Integration with overall liability framework

**Enforcement Mechanisms:**
- Where Seller's guarantees/obligations are unenforceable due to Seller insolvency/reorganization, they are nevertheless enforceable in full against the Guarantor
- Subject to requirement that Seller first defaulted before demand on Guarantor
- Clear enforcement procedures and timing
- Integration with overall enforcement framework

**Security Independence:**
- The guarantee is in addition to, and not affected by, any other security or guarantees the Buyer may possess
- Clear independence from other security arrangements
- Integration with overall security framework

Generate comprehensive secondary obligor guarantee framework that establishes precise protection and enforcement mechanisms.
"""

    def get_article_11_clause_11_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 11.2 - Guarantee of the Buyer's Guarantor"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A legal counsel drafting Section 11.2 ("Guarantee of the Buyer's Guarantor") for a cross-border Share Purchase Agreement. You have extensive experience in drafting comprehensive mirror-image secondary obligor guarantees that ensure balanced protection for sellers in complex transactions.

**INSTRUCTION:**
Draft Clause 11.2 - GUARANTEE OF THE BUYER'S GUARANTOR for Article 11 of the Sales Purchase Agreement. This clause must establish comprehensive mirror-image secondary obligor guarantee framework, including guarantee scope, continuing nature, liability caps, and enforcement mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex guarantee requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific guarantee considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international guarantee implications
- Guarantee Framework: Multi-jurisdictional mirror-image secondary obligor protection mechanisms

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Secondary Obligor**: Establish Buyer's Guarantor as secondary obligor (enkel borgen)
2. **Guarantee Scope**: Cover all Buyer's obligations, commitments, undertakings, warranties and indemnities
3. **Continuing Nature**: Ensure guarantee remains in force as long as Buyer remains liable
4. **Liability Cap**: Cap aggregate liability at Purchase Price
5. **Enforcement**: Address enforcement against Guarantor after Buyer default
6. **Security Independence**: Ensure guarantee is additional to other Seller-held security
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Guarantee Framework:**
- The Buyer's Guarantor, as secondary obligor (enkel borgen), guarantees all Buyer's obligations, commitments, undertakings, warranties and indemnities under or pursuant to the SPA ("Buyer's Guaranteed Obligations")
- Clear guarantee scope and secondary obligor nature
- Integration with overall guarantee framework

**Continuing Effect:**
- Guarantee remains in force as long as the Buyer remains liable
- Including through dissolution, reconstruction, reorganisation, or insolvency
- The guarantee is a continuing obligation
- Covers the ultimate balance, and is not reduced by any intermediate settlement or discharge

**Liability Limitations:**
- Aggregate liability of {getattr(analysis, 'buyer_guarantor_name', '[BUYER_GUARANTOR_NAME]')} is capped at {getattr(analysis, 'purchase_price', '[PURCHASE_PRICE]')}
- Clear liability calculation and documentation requirements
- Integration with overall liability framework
- Consistency with Seller's Guarantor liability framework

**Enforcement Mechanisms:**
- If Buyer's obligations become unenforceable due to Buyer's insolvency, restructuring, or dissolution, they are still fully enforceable against the Guarantor
- But only after Buyer default
- Clear enforcement procedures and timing
- Integration with overall enforcement framework

**Security Independence:**
- Guarantee is in addition to and not affected by other Seller-held security
- Clear independence from other security arrangements
- Integration with overall security framework
- Mirror-image protection to Seller's Guarantor framework

Generate comprehensive mirror-image secondary obligor guarantee framework that establishes precise protection and enforcement mechanisms.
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