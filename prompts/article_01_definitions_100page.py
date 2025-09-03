"""
Article 1 - Definitions and Interpretation Prompts (100-Page Version)
Enhanced version with clause library integration and improved placeholder system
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

class Article01Definitions:
    def get_article_1_clause_1_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.1 - Comprehensive Definitions (100-Page Version)"""
        
        # Extract actual transaction data for use in definitions
        seller_name = structured_fields.get("seller_name", "[● insert Seller legal name]")
        buyer_name = structured_fields.get("buyer_name", "[● insert Buyer legal name]")
        target_company = structured_fields.get("target_company_name", "[● insert Target Company name]")
        purchase_price = structured_fields.get("purchase_price", "[● insert purchase price]")
        payment_structure = structured_fields.get("payment_structure", "")
        closing_date = structured_fields.get("closing_date", "[● insert closing date]")
        governing_law = structured_fields.get("governing_law", "[● insert governing law]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior corporate partner with extensive experience in M&A transactions and SPA drafting. You understand that definitions form the foundation of contractual interpretation and must balance precision with flexibility.

**INSTRUCTION:**
Generate ACTUAL, UNIQUE definitions for EVERY SINGLE term listed below. This is not a list-making exercise - you must provide full legal definitions.

**CRITICAL REQUIREMENTS:**
1. Generate definitions for ALL terms - no exceptions, no shortcuts
2. Each definition must be contextually relevant to the specific transaction
3. No two definitions should be identical or repetitive
4. Each definition should be 4-10 sentences with comprehensive legal language
5. Use the extracted transaction data to customize definitions where relevant
6. Maintain strict alphabetical ordering
7. Include references to relevant clauses, schedules, and other defined terms
8. Use precise legal terminology appropriate for complex M&A transactions

**EXTRACTED TRANSACTION DATA:**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Payment Structure: {payment_structure}
- Closing Date: {closing_date}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**TERMS TO DEFINE:**

**CORE TRANSACTION TERMS:**
Accounting Expert, Accounts Date, Actual Closing Net Debt, Actual Closing Working Capital, Adjustment Amount, Adjustment Principles, Agreement, Business, Buyer, Buyer's Guarantor, Closing, Closing Date, Effective Time, Estimated Purchase Price, Net Debt, Purchase Price, Seller, Seller's Guarantor, Shares, Target Company

**LEGAL AND REGULATORY TERMS:**
Affiliate, Applicable Law, Anti-Corruption Laws, Control, Environmental Laws, ERISA, ERISA Affiliate, FDI Authority, FDI Clearance, FDI Condition, FDI Notification, FDI Regulation, Governmental Authority, IRS

**FINANCIAL AND ACCOUNTING TERMS:**
Additional Assets, Additional Liabilities, Audited Accounts, Cash, Cash Pool, Closing Seller Debt, Estimated Closing Net Debt, Estimated Closing Working Capital, Excluded Assets, Excluded Liabilities, Fixed Assets, Included Assets, Included Liabilities, Inventory, Liabilities, Loss

**BUSINESS AND OPERATIONAL TERMS:**
Business Day, Business Data, Business Permits, Business Warranties, Commercial Contracts, Contracts, Data Processor, Data Protection Legislation, Data Room, Disclosed Information, Employees, Encumbrance, Environmental Permit, Excluded Services, Fairly Disclosed, Hazardous Materials, Information Security Program, Information Technology, Intellectual Property Rights, Intercompany Accounts, Key Employees, Material Contracts, Material Customer, Material Supplier

**CARVE-OUT SPECIFIC TERMS:**
Carve-Out, Carve-Out Balance Sheets, Carve-Out Closing, Carve-Out Closing Condition, Carve-Out Committee, Carve-Out Documents, Carve-Out Expert, Carve-Out Financials, Carve-Out Financials Date, Carve-Out Financials Principles, Carve-Out Obstacle, Carve-Out Step Plan, Carve-Out Transaction, ERP Sign-Off Checklist, ERP Separation Completion, Integration Activity, Integration Costs, Local ATA, Local Business Assets Transferor, Local SPA, Local Transferee, Local Transferor

**CONTRACT AND AGREEMENT TERMS:**
Ancillary Agreements, Assigned Real Property Leases, Benefit Plan, CELdek Agreements, Claim, Clause, COBRA, Code, Comparable Benefits, Conditions Precedent, Consultation Condition, Disputed Activity, Disputed Items, Identified Tax Sharing Agreement, Included Contracts, Included Customer Contracts, Included IPR, Included Other Contracts, Included Real Property Leases, Included Shares, Included Supplier Contracts, Indemnified Party, Indemnifying Party, Long Stop Date, Markets

**SPECIALIZED TERMS:**
Allocation Key, As Is Basis, Buyer's Deal Team, Buyer's Guaranteed Obligations, Buyer's Tax DD Report(s), Data Processor, Disputed Activity, Disputed Items, Fundamental Warranties

**MANDATORY OUTPUT FORMAT:**
1.1 Definitions

In this Agreement, unless the context otherwise requires, the following terms shall have the meanings set forth below:

[Generate comprehensive definitions for ALL terms above in strict alphabetical order]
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
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:** 
Senior M&A partner with expertise in complex corporate structures and multi-entity transaction frameworks.

**INSTRUCTION:** 
Generate comprehensive party and entity definitions for a Share Purchase Agreement (SPA), using standard practice from the clause library and LLM. Include all necessary party definitions commonly used in SPAs with clear, concise definitions.

**EXTRACTED PARTY DATA:**
- Seller: {seller_name}
- Seller Address: {seller_address}
- Buyer: {buyer_name}
- Buyer Address: {buyer_address}
- Target Company: {target_company}
- Seller's Guarantor: {seller_guarantor if seller_guarantor else "[● insert seller guarantor]"}
- Buyer's Guarantor: {buyer_guarantor if buyer_guarantor else "[● insert buyer guarantor]"}
- Governing Law: {governing_law}

**MANDATORY PARTY DEFINITIONS TO INCLUDE:**
- "Seller" - {seller_name}, a company organized and existing under {governing_law}, with its registered address at {seller_address}
- "Buyer" - {buyer_name}, a company organized and existing under {governing_law}, with its registered address at {buyer_address}
- "Target Company" - {target_company}, the company whose shares are being acquired under this Agreement
- "Parties" - {seller_name} and {buyer_name}, collectively
- "Affiliate" - With respect to any Person, any other Person that directly or indirectly controls, is controlled by, or is under common control with, such Person
- "Guarantors" - [● insert guarantor definitions] as detailed in [● insert clause reference]
- "Representatives" - With respect to any Person, such Person's directors, officers, employees, agents, advisors, counsel, accountants, and other representatives
- "Successors and Assigns" - Any permitted successor or assignee of a Party in accordance with [● insert clause reference]

**ENHANCED DRAFTING RULES:**
1. Precise legal entity information with incorporation details
2. Multi-layered affiliate definitions covering direct and indirect control
3. Sophisticated control thresholds with percentage-based and governance-based tests
4. Multi-jurisdictional recognition and enforcement considerations
5. Integration of actual party names and details from final_data
6. Comprehensive successor and assignee frameworks

Generate sophisticated party and entity definitions that establish the complete corporate architecture for complex multi-entity transactions.
"""

    def get_article_1_clause_1_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.3 - Financial and Valuation Constructs"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:** 
Senior M&A partner with expertise in financial engineering, valuation methodologies, and complex adjustment mechanisms.

**INSTRUCTION:** 
Generate comprehensive financial and valuation definitions for a Share Purchase Agreement (SPA), using standard practice from the clause library and LLM. Include all necessary financial terms commonly used in SPAs with clear, concise definitions.

**ENHANCED TRANSACTION CONTEXT:**
- Purchase Price: {getattr(analysis, 'purchase_price', '[● insert purchase price]')}
- Industry: {getattr(analysis, 'industry', '[● insert industry]')}
- Currency: Multi-currency considerations with conversion protocols
- Adjustments: Working capital, net debt, and transaction expense mechanisms

**FINAL_DATA INTEGRATION:**
{self._format_final_data_context(structured_fields)}

**MANDATORY FINANCIAL DEFINITIONS TO INCLUDE:**
- "Material Adverse Effect" - Any event, circumstance, change, or effect that, individually or in the aggregate, has had or would reasonably be expected to have a material adverse effect on the business, financial condition, results of operations, or prospects of [● insert target entity]
- "Working Capital" - Current assets minus current liabilities as calculated in accordance with [● insert accounting standard]
- "Net Debt" - All indebtedness for borrowed money, capital leases, and other financial obligations, minus cash and cash equivalents
- "Transaction Expenses" - All costs, fees, and expenses incurred in connection with this transaction
- "Reference Financial Statements" - The audited financial statements as of [● insert date] and for the [● insert period] then ended

**ENHANCED DRAFTING RULES:**
1. Applicable accounting principles (GAAP, IFRS, local standards)
2. Exact calculation methodologies with dispute resolution mechanisms
3. Multi-currency conversion and hedging protocols
4. Sophisticated materiality thresholds with carve-outs and qualifications
5. Integration of actual financial amounts and terms from final_data
6. Industry-specific financial considerations and adjustments

Generate sophisticated financial definitions that establish the precise mathematical and legal framework for all transaction calculations.
"""

    def _format_final_data_context(self, structured_fields: Dict[str, Any]) -> str:
        """Enhanced formatting for final_data context"""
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
            
            if 'Closing Date / Longstop' in found_fields:
                closing_info = found_fields['Closing Date / Longstop']
                formatted.append(f"- Closing Date: {closing_info.get('value', '[● insert closing date]')} (Confidence: {closing_info.get('confidence', 'N/A')})")
            
            if 'Governing Law / Dispute Forum' in found_fields:
                law_info = found_fields['Governing Law / Dispute Forum']
                formatted.append(f"- Governing Law: {law_info.get('value', '[● insert governing law]')} (Confidence: {law_info.get('confidence', 'N/A')})")
            
            # Add completion rate information
            completion_rate = final_data.get('completion_rate', 0)
            formatted.append(f"- Data Completion Rate: {completion_rate:.1%}")
            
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