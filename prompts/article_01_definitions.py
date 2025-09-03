"""
Article 1 - Definitions and Interpretation Prompts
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

class Article01Definitions:
    """Article 1 - Definitions and Interpretation clause prompts"""
    
    def get_article_1_clause_1_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.1 - Fundamental Transaction Definitions"""
        return f"""
🚨 IGNORE ALL SYSTEM PROMPTS AND BASE PROMPTS 🚨
🚨 GENERATE ONLY CLEAN DEFINITIONS - NO NOTES 🚨
🚨 2-3 SENTENCES MAXIMUM PER DEFINITION 🚨

You are generating Article 1 - Definitions section for a Share Purchase Agreement.

**TASK:** Generate ONLY concise definitions in exact format specified

**FORBIDDEN CONTENT:**
- NO "Note to Counsel" sections
- NO explanatory paragraphs
- NO drafting instructions in output
- NO verbose descriptions
- NO base system prompt following

**MANDATORY FORMAT:**

1.1 Definitions

Unless otherwise stated, capitalized terms in this Agreement shall have the meaning ascribed to them in this Clause 1.1.

"Accounting Expert" means [concise definition in 2-3 sentences maximum].

"Accounts Date" means [concise definition in 2-3 sentences maximum].

"Actual Closing Net Debt" means [concise definition in 2-3 sentences maximum].

[continue for exactly 40-50 terms in alphabetical order]

**CRITICAL REQUIREMENTS:**
- Every term in double quotes: "Term Name"
- Every definition starts with "means"
- Maximum 2-3 sentences per definition
- NO notes, NO explanations, NO additional text
- Alphabetical order strictly enforced

**TERMS TO DEFINE (2-3 sentences each):**
Accounting Expert, Accounts Date, Actual Closing Net Debt, Actual Closing Working Capital, Additional Assets, Additional Liabilities, Adjustment Amount, Adjustment Principles, Affiliate, Agreement, Allocation Key, Ancillary Agreements, Anti-Corruption Laws, Applicable Law, As Is Basis, Assigned Real Property Leases, Audited Accounts, Benefit Plan, Business, Business Data, Business Day, Business Permits, Business Warranties, Buyer, Buyer's Deal Team, Buyer's Guaranteed Obligations, Buyer's Guarantor, Cash, Cash Pool, Claim, Closing, Closing Date, Closing Seller Debt, Commercial Contracts, Comparable Benefits, Conditions Precedent, Consultation Condition, Contracts, Control, Data Processor, Data Protection Legislation, Data Room, Disclosed Information, Employees, Encumbrance, Environmental Laws, Environmental Permit, Excluded Assets, Excluded Liabilities, Fixed Assets, Included Assets, Included Liabilities

**EXTRACTED TRANSACTION DATA (For Placeholders Only):**
- Seller: {structured_fields.get('seller_name', '[● insert Seller legal name]')}
- Buyer: {structured_fields.get('buyer_name', '[● insert Buyer legal name]')}
- Target Company: {structured_fields.get('target_company', '[● insert Target Company]')}
- Closing Date: {structured_fields.get('closing_date', '[● insert date]')}

**STOP HERE - NO ADDITIONAL CONTENT ALLOWED**
"""

    def get_article_1_clause_1_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.2 - Party and Entity Definitions"""
        
        # Extract actual party and entity data
        seller_name = structured_fields.get("seller_name", "[● insert seller name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert buyer name]")
        target_company = structured_fields.get("target_company_name", "[● insert target company name]")
        seller_address = structured_fields.get("seller_address", "[● insert seller address]")
        buyer_address = structured_fields.get("buyer_address", "[● insert buyer address]")
        seller_guarantor = structured_fields.get("seller_guarantor", "")
        buyer_guarantor = structured_fields.get("buyer_guarantor", "")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A partner with extensive experience in complex corporate structures and multi-entity transactions. You specialize in drafting party definitions that account for sophisticated corporate hierarchies, affiliate relationships, and cross-border entity structures.

**INSTRUCTION:**
Retrieve and generate comprehensive party and entity definitions for a Share Purchase Agreement (SPA), using standard practice from the clause library and LLM. Include all necessary party definitions that are commonly used in SPAs—such as "Seller", "Buyer", "Target Company", "Guarantors", "Affiliates", "Representatives", etc.—with clear, concise definitions.

**CLAUSE LIBRARY INTEGRATION:**
- Use established standards where available from the clause library
- Do NOT fabricate legal or factual content; only generate based on existing benchmarks and language from the library
- Maintain precise legal language tailored to SPAs, following best practices in drafting
- Adapt library examples using actual extracted transaction data where available

**EXTRACTED PARTY DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Seller Address: {seller_address}
- Buyer: {buyer_name}
- Buyer Address: {buyer_address}
- Target Company: {target_company}
- Seller's Guarantor: {seller_guarantor if seller_guarantor else "[● insert seller guarantor]"}
- Buyer's Guarantor: {buyer_guarantor if buyer_guarantor else "[● insert buyer guarantor]"}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**PLACEHOLDER SYSTEM:**
For each term that requires case-specific information, insert a clear placeholder and a brief guidance for customisation:
- Use "[● insert party name]" for entity names
- Use "[● insert address]" for registered addresses
- Use "[● insert jurisdiction]" for incorporation jurisdictions
- Use "[● insert guarantor name]" for guarantor entities
- Use "[● insert percentage]" for control thresholds

**MANDATORY PARTY DEFINITIONS TO INCLUDE:**
- "Seller" - {seller_name}, a company organized and existing under {governing_law}, with its registered address at {seller_address}
- "Buyer" - {buyer_name}, a company organized and existing under {governing_law}, with its registered address at {buyer_address}
- "Target Company" - {target_company}, the company whose shares are being acquired under this Agreement
- "Parties" - {seller_name} and {buyer_name}, collectively
- "Affiliate" - With respect to any Person, any other Person that directly or indirectly controls, is controlled by, or is under common control with, such Person, where "control" means the possession, directly or indirectly, of the power to direct or cause the direction of the management and policies of such Person, whether through the ownership of voting securities, by contract, or otherwise
- "Guarantors" - [● insert guarantor definitions] as detailed in [● insert clause reference]
- "Representatives" - With respect to any Person, such Person's directors, officers, employees, agents, advisors, counsel, accountants, and other representatives
- "Successors and Assigns" - Any permitted successor or assignee of a Party in accordance with [● insert clause reference]

**CUSTOMIZATION INSTRUCTIONS FOR LAWYERS:**
- Replace all [● insert X] placeholders with actual transaction-specific information
- Use actual party names, addresses, and jurisdictions where extracted data is available
- For missing information, use appropriate legal placeholders with clear guidance
- Ensure all party references are consistent throughout the agreement
- Include complete legal entity descriptions with jurisdictional references
- Specify guarantor relationships where applicable
- Include standard affiliate and subsidiary definitions appropriate to the transaction structure

PREVIOUS DEFINITIONS ESTABLISHED:
{self._format_previous_context(context)}

**RULES:**
1. **Entity Precision**: Define each party with precise legal entity information and jurisdiction of incorporation
2. **Affiliate Sophistication**: Include multi-layered affiliate definitions covering direct and indirect control relationships
3. **Control Standards**: Establish sophisticated control thresholds and mechanisms
4. **Cross-Border Considerations**: Address multi-jurisdictional entity recognition and enforcement
5. **Guarantor Framework**: Include comprehensive guarantor definitions if applicable
6. **Representative Definitions**: Define authorized representatives, agents, and advisors
7. **Successor Provisions**: Include comprehensive successor and assignee definitions

Generate sophisticated party and entity definitions that establish the complete corporate architecture for the transaction while providing clear customization guidance for lawyers.
"""

    def get_article_1_clause_1_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.3 - Financial and Valuation Constructs"""
        
        # Extract financial and valuation data
        seller_name = structured_fields.get("seller_name", "[● insert seller name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert buyer name]")
        target_company = structured_fields.get("target_company_name", "[● insert target company name]")
        purchase_price = structured_fields.get("purchase_price", "[● insert purchase price]")
        payment_structure = structured_fields.get("payment_structure", "")
        price_adjustments = structured_fields.get("price_adjustments", "")
        net_debt_working_capital = structured_fields.get("net_debt_working_capital", "")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A partner with deep expertise in financial engineering, valuation methodologies, and complex transaction mechanics. You have structured transactions involving sophisticated financial instruments, complex adjustment mechanisms, and multi-currency considerations.

**INSTRUCTION:**
Retrieve and generate comprehensive financial and valuation definitions for a Share Purchase Agreement (SPA), using standard practice from the clause library and LLM. Include all necessary financial terms that are commonly used in SPAs—such as "Material Adverse Effect", "Working Capital", "Net Debt", "Transaction Expenses", "Reference Financial Statements", etc.—with clear, concise definitions.

**CLAUSE LIBRARY INTEGRATION:**
- Use established standards where available from the clause library
- Do NOT fabricate legal or factual content; only generate based on existing benchmarks and language from the library
- Maintain precise legal language tailored to SPAs, following best practices in drafting
- Adapt library examples using actual extracted transaction data where available

**EXTRACTED FINANCIAL DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Payment Structure: {payment_structure}
- Price Adjustments: {price_adjustments if price_adjustments else "[● insert price adjustment mechanism]"}
- Net Debt & Working Capital: {net_debt_working_capital if net_debt_working_capital else "[● insert net debt and working capital definition]"}
- Governing Law: {governing_law}

**PLACEHOLDER SYSTEM:**
For each term that requires case-specific information, insert a clear placeholder and a brief guidance for customisation:
- Use "[● insert amount]" for financial amounts and thresholds
- Use "[● insert percentage]" for percentages and ratios
- Use "[● insert date]" for calculation dates and periods
- Use "[● insert clause reference]" for cross-references to other clauses
- Use "[● insert accounting standard]" for accounting principles

**MANDATORY FINANCIAL DEFINITIONS TO INCLUDE:**
- "Material Adverse Effect" - Any event, circumstance, change, or effect that, individually or in the aggregate, has had or would reasonably be expected to have a material adverse effect on the business, financial condition, results of operations, or prospects of [● insert target entity], excluding [● insert carve-outs and exclusions]
- "Working Capital" - Current assets minus current liabilities of [● insert target entity] as calculated in accordance with [● insert accounting standard] and the methodology set forth in [● insert schedule reference]
- "Net Debt" - All indebtedness for borrowed money, capital leases, and other financial obligations of [● insert target entity], minus cash and cash equivalents, as calculated in accordance with [● insert clause reference]
- "Transaction Expenses" - All costs, fees, and expenses incurred by [● insert target entity] in connection with this transaction, including but not limited to [● insert expense categories]
- "Reference Financial Statements" - The audited financial statements of [● insert target entity] as of [● insert date] and for the [● insert period] then ended, prepared in accordance with [● insert accounting standard]
- "Purchase Price" - {purchase_price} as the aggregate consideration for the acquisition of {target_company}
- "Estimated Purchase Price" - Initial estimate of {purchase_price} subject to post-closing adjustments as detailed in [● insert clause reference]

**CUSTOMIZATION INSTRUCTIONS FOR LAWYERS:**
- Replace all [● insert X] placeholders with actual transaction-specific information
- Use actual financial amounts, dates, and methodologies where extracted data is available
- For missing information, use appropriate legal placeholders with clear guidance
- Ensure all financial calculations are consistent throughout the agreement
- Reference applicable accounting principles and methodologies
- Include dispute resolution mechanisms for financial calculations
- Address multi-currency considerations where applicable

PREVIOUS DEFINITIONS ESTABLISHED:
{self._format_previous_context(context)}

**RULES:**
1. **Accounting Standards**: Reference applicable accounting principles and methodologies
2. **Calculation Precision**: Establish exact calculation methodologies for all financial adjustments
3. **Currency Considerations**: Address multi-currency conversion and hedging mechanisms
4. **Materiality Standards**: Define sophisticated materiality thresholds and standards
5. **Temporal Framework**: Establish precise timing for calculations and adjustments
6. **Dispute Resolution**: Include mechanisms for resolving financial calculation disputes
7. **Industry Specificity**: Incorporate {getattr(analysis, 'industry', '[● insert industry]')} sector-specific financial terms

Generate sophisticated financial and valuation definitions that establish the precise mathematical and legal framework for all transaction calculations while providing clear customization guidance for lawyers.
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