"""
Article 14 - Payment Prompts
Ultra-detailed prompts for SPA payment clauses with chain prompting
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
    
class Article14Payment:
    def get_article_14_clause_14_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.1 - Purchase Price Adjustment"""
        
        # Extract payment and financial data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        purchase_price = structured_fields.get("purchase_price", "[PURCHASE_PRICE]")
        payment_structure = structured_fields.get("payment_structure", "")
        price_adjustments = structured_fields.get("price_adjustments", "")
        closing_date = structured_fields.get("closing_date", "[CLOSING_DATE]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are acting as senior transactional lawyer drafting Section 14 ("Payments") of a Share Purchase Agreement. You have extensive experience in drafting comprehensive payment mechanics that establish clear adjustment effects and payment frameworks.

**INSTRUCTION:**
Draft Clause 14.1 - PURCHASE PRICE ADJUSTMENT for Article 14 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Payment Structure: {payment_structure}
- Price Adjustments: {price_adjustments if price_adjustments else "Net debt adjustment, working capital true-up"}
- Closing Date: {closing_date}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference actual purchase price "{purchase_price}" in all adjustment calculations
2. Apply adjustments between "{seller_name}" and "{buyer_name}"
3. Reference acquisition of "{target_company}"
4. Use specific adjustment mechanisms "{price_adjustments}"
5. Apply "{governing_law}" to payment obligations and adjustments

**PURCHASE PRICE ADJUSTMENT WITH EXTRACTED DATA:**
- Base Purchase Price: {purchase_price} paid by {buyer_name} to {seller_name}
- Adjustment Scope: {price_adjustments if price_adjustments else "Working capital and net debt adjustments"}
- Transaction Reference: Acquisition of {target_company}
- Payment Framework: Governed by {governing_law}
- Settlement Date: Adjustments calculated from {closing_date}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all payment and financial settlement aspects
8. Include specific payment mechanism and timing frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **PAYMENT FRAMEWORKS**: Use established payment and settlement patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **FINANCIAL STRUCTURES**: Use proven payment mechanism and timing frameworks from clause library
- **SETTLEMENT PATTERNS**: Apply payment settlement and completion mechanism patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Seller Payment Adjustment**: Any payment made by Seller under Clause 10 or indemnity/covenant must reduce Purchase Price
2. **Buyer Payment Adjustment**: Any payment made by Buyer for breach/Agreement indemnity/covenant must increase Purchase Price
3. **Applicable Law**: All adjustments subject to Applicable Law permissions
4. **Deemed Effect**: Establish deemed reduction/increase mechanisms
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Seller Payment Adjustment:**
- Any payment made by Seller under Clause 10 (or any indemnity/covenant in the Agreement) must, as permitted by Applicable Law, be deemed to reduce the Purchase Price
- Clear adjustment mechanism and calculation
- Integration with overall purchase price framework
- Coordination with indemnity and covenant provisions

**Buyer Payment Adjustment:**
- Any payment made by Buyer for breach/Agreement indemnity/covenant, as permitted by law, must be deemed to increase the Purchase Price
- Clear adjustment mechanism and calculation
- Integration with overall purchase price framework
- Coordination with breach and indemnity provisions

**Applicable Law Integration:**
- All adjustments subject to Applicable Law permissions
- Clear legal compliance requirements
- Integration with overall legal framework
- Coordination with regulatory requirements

**Deemed Effect Framework:**
- Establish deemed reduction/increase mechanisms
- Clear calculation and documentation requirements
- Integration with overall adjustment framework
- Coordination with payment tracking

Generate comprehensive purchase price adjustment framework that establishes precise payment mechanics and adjustment effects.
"""

    def get_article_14_clause_14_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.2 - No Set-off, Counterclaim or Deduction"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are acting as senior transactional lawyer drafting payment mechanics for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive payment provisions that establish clear set-off and deduction limitations.

**INSTRUCTION:**
Draft Clause 14.2 - NO SET-OFF, COUNTERCLAIM OR DEDUCTION for Article 14 of the Sales Purchase Agreement. This clause must establish comprehensive payment framework, including set-off prohibitions and deduction limitations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex payment requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific payment considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international payment implications
- Payment Framework: Multi-jurisdictional payment mechanics and limitations

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Payment Requirements**: All payments by any Party under the Agreement must be made without set-off, counterclaim, deduction, or withholding
2. **Legal Exception**: Exception only as required by Applicable Law
3. **Clear Prohibition**: Establish comprehensive prohibition framework
4. **Integration**: Ensure integration with overall payment framework
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Payment Requirements:**
- All payments by any Party under the Agreement must be made without set-off, counterclaim, deduction, or withholding
- Clear prohibition scope and application
- Integration with overall payment framework
- Coordination with payment mechanics

**Legal Exception:**
- Exception only as required by Applicable Law
- Clear exception scope and application
- Integration with legal compliance framework
- Coordination with regulatory requirements

**Prohibition Framework:**
- Establish comprehensive prohibition framework
- Clear scope and application
- Integration with overall agreement framework
- Protection against unauthorized deductions

Generate comprehensive payment framework that establishes precise set-off and deduction limitations.
"""

    def get_article_14_clause_14_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.3 - Withholding, Gross-up, and Notification Procedures"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are acting as senior transactional lawyer drafting withholding and gross-up procedures for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive tax withholding provisions that establish clear notification and refund mechanisms.

**INSTRUCTION:**
Draft Clause 14.3 - WITHHOLDING, GROSS-UP, AND NOTIFICATION PROCEDURES for Article 14 of the Sales Purchase Agreement. This clause must establish comprehensive withholding framework, including notification procedures, deduction mechanisms, and refund obligations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex withholding requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific tax considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international tax implications
- Tax Framework: Multi-jurisdictional withholding and gross-up procedures

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Notification Requirements**: Each Party must promptly notify the other if deduction/withholding is required by law
2. **Documentation Opportunity**: Give reasonable opportunity to provide required documentation
3. **Deduction and Withholding**: Payer may deduct and withhold if required
4. **Demonstration Requirements**: Demonstrate actual payment to Tax Authority after reporting period
5. **Refund Obligation**: Promptly refund if demonstration not possible
6. **Deemed Payment**: Deducted/withheld and remitted amount is deemed paid
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Notification Framework:**
- Each Party must:
  - Promptly notify the other if it reasonably determines deduction/withholding on a payment is required by law
  - Give the other Party a reasonable opportunity to provide required documentation to reduce/eliminate the deduction/withholding
- Clear notification requirements and timing
- Integration with overall communication framework

**Deduction and Withholding:**
- If deduction/withholding is required, the payer may deduct and withhold, but must:
  - Demonstrate actual payment of that amount to the Tax Authority after reporting period
  - If such demonstration is not possible, must promptly refund the amount to the other Party
- Clear deduction procedures and requirements
- Integration with tax compliance framework

**Deemed Payment:**
- Any deducted/withheld and remitted amount is deemed paid, subject to Clause 14.4
- Clear deemed payment mechanism
- Integration with overall payment framework
- Coordination with refund procedures

Generate comprehensive withholding framework that establishes precise notification and refund mechanisms.
"""

    def get_article_14_clause_14_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.4 - Tax Gross-up (Indemnity/Compensation/Breach)"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are acting as senior transactional lawyer drafting tax gross-up provisions for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive gross-up mechanisms that ensure after-tax position protection.

**INSTRUCTION:**
Draft Clause 14.4 - TAX GROSS-UP (INDEMNITY/COMPENSATION/BREACH) for Article 14 of the Sales Purchase Agreement. This clause must establish comprehensive gross-up framework, including breach compensation and after-tax position protection.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex gross-up requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific tax considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international tax implications
- Tax Framework: Multi-jurisdictional gross-up and compensation mechanisms

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Gross-up Trigger**: If Seller must pay Buyer for breach of Clause 10.1.1 or other indemnity, and payment suffers tax deduction/withholding
2. **Recipient Tax**: Or recipient has to pay Tax on the amount
3. **Gross-up Obligation**: Seller must gross up the payment so Buyer is in the same after-tax position as if the breach had not occurred
4. **No Deduction Exception**: Applies even if no deduction at source — if the recipient is taxed by reason of receipt, gross-up applies
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Gross-up Trigger:**
- If Seller must pay Buyer for breach of Clause 10.1.1 or other indemnity, and the payment suffers tax deduction/withholding, or recipient has to pay Tax on the amount
- Clear trigger conditions and application
- Integration with breach and indemnity framework
- Coordination with tax assessment

**Gross-up Obligation:**
- Seller must gross up the payment so Buyer is in the same after-tax position as if the breach had not occurred
- Clear gross-up calculation and requirements
- Integration with overall compensation framework
- Protection of after-tax position

**No Deduction Exception:**
- This applies even if no deduction at source — if the recipient is taxed by reason of receipt, gross-up applies
- Clear exception scope and application
- Integration with overall tax framework
- Comprehensive protection mechanism

Generate comprehensive gross-up framework that establishes precise compensation and after-tax position protection mechanisms.
"""

    def get_article_14_clause_14_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.5 - Standard of Effort and Procedure"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are acting as senior transactional lawyer drafting standard of effort and procedure provisions for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive effort standards that establish clear compliance requirements.

**INSTRUCTION:**
Draft Clause 14.5 - STANDARD OF EFFORT AND PROCEDURE for Article 14 of the Sales Purchase Agreement. This clause must establish comprehensive effort framework, including legal compliance and procedure standards.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex effort requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific compliance considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compliance implications
- Compliance Framework: Multi-jurisdictional effort standards and procedures

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Legal Compliance**: All above are subject to Applicable Law (no breach of law required)
2. **Defined Terms**: All defined terms and clause cross-references must be preserved and capitalized as per the SPA
3. **Procedure Standards**: Establish clear procedure and compliance standards
4. **Integration**: Ensure integration with overall payment framework
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Legal Compliance:**
- All above are subject to Applicable Law (no breach of law required)
- Clear compliance requirements and standards
- Integration with overall legal framework
- Coordination with regulatory requirements

**Defined Terms Preservation:**
- All defined terms and clause cross-references must be preserved and capitalized as per the SPA
- Clear term usage and consistency
- Integration with overall defined terms framework
- Coordination with SPA structure

**Procedure Standards:**
- Establish clear procedure and compliance standards
- Integration with overall payment framework
- Coordination with legal compliance requirements

Generate comprehensive effort framework that establishes precise compliance and procedure standards.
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