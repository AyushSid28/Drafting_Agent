"""
Article 13 - Tax Covenant Prompts
Ultra-detailed prompts for SPA tax covenant clause with chain prompting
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

class Article13TaxCovenant:
    def get_article_13_clause_13_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 13.1 - Tax Covenant"""
        
        # Extract tax and covenant data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        tax_jurisdiction = structured_fields.get("tax_jurisdiction", "")
        tax_obligations = structured_fields.get("tax_obligations", "")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A counsel drafting Tax Covenant provisions for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive tax covenant frameworks that establish clear activation conditions and conditional enforceability mechanisms.

**INSTRUCTION:**
Draft Clause 13.1 - TAX COVENANT for Article 13 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Tax Jurisdiction: {tax_jurisdiction if tax_jurisdiction else governing_law}
- Tax Obligations: {tax_obligations if tax_obligations else "Standard pre-closing tax liabilities"}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific seller "{seller_name}" in tax covenant obligations
2. Apply to acquisition of "{target_company}" and related tax liabilities
3. Protect buyer "{buyer_name}" from pre-closing tax exposures
4. Use actual tax jurisdiction "{tax_jurisdiction if tax_jurisdiction else governing_law}"
5. Apply "{governing_law}" to covenant enforceability

**TAX COVENANT WITH EXTRACTED DATA:**
- Covenant Party: {seller_name} provides tax indemnification
- Protected Party: {buyer_name} as acquiring party
- Target Entity: Tax liabilities related to {target_company}
- Tax Framework: Under {tax_jurisdiction if tax_jurisdiction else governing_law} tax law
- Legal Enforcement: Governed by {governing_law}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all tax covenant and indemnity aspects
8. Include specific tax liability and protection frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **TAX COVENANT FRAMEWORKS**: Use established tax covenant and indemnity patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **TAX LIABILITY STRUCTURES**: Use proven tax liability and protection frameworks from clause library
- **INDEMNITY PATTERNS**: Apply tax indemnity and covenant mechanism patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Activation Condition**: State expressly that Schedule 13 provisions only become operative on and from Closing
2. **Conditional Enforceability**: Confirm Schedule 13 is of no force or effect until Closing actually occurs
3. **Defined Terms**: Use all relevant SPA defined terms including "Closing" and "Schedule 13"
4. **Language Integrity**: No paraphrasing permitted; maintain exact language and style
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Activation Framework:**
- State expressly that the provisions of Schedule 13 (Tax Covenant) only become operative on and from Closing
- Clear activation timing and conditions
- Integration with overall closing framework
- Coordination with tax covenant provisions

**Conditional Enforceability:**
- Confirm that Schedule 13 is of no force or effect (and imposes no obligations or rights) until Closing actually occurs
- Clear enforceability conditions and timing
- Integration with overall enforcement framework
- Protection against pre-closing obligations

**Defined Terms Integration:**
- Use all relevant SPA defined terms, including but not limited to:
  - "Closing"
  - "Schedule 13"
- Clear term usage and consistency
- Integration with overall defined terms framework
- Coordination with tax covenant structure

**Language and Style:**
- No paraphrasing permitted
- Draft the clause in the language and style provided
- Maintain exact language integrity
- Preserve original intent and scope

Generate comprehensive tax covenant framework that establishes precise activation conditions and conditional enforceability mechanisms.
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