"""
Article 6 - Warranties of the Seller Prompts
Ultra-detailed prompts for SPA warranty clauses with chain prompting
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

class Article06Warranties:
    """Article 6 - Warranties of the Seller clause prompts"""
    
    def get_article_6_clause_6_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.1 - Seller Warranty: Authority"""
        
        # Extract seller and authority data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        seller_address = structured_fields.get("seller_address", "[SELLER_ADDRESS]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel at a global law firm with extensive expertise in drafting, reviewing, and negotiating cross-border Share Purchase Agreements under European law, including relevant local corporate law. You specialize in authority and capacity warranties that ensure enforceability and compliance with corporate governance norms.

**INSTRUCTION:**
Draft Clause 6.1 - SELLER WARRANTY: AUTHORITY for Article 6 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Seller Address: {seller_address}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific seller "{seller_name}" in all warranty statements
2. Apply to the sale of "{target_company}" shares to "{buyer_name}"
3. Reference seller's jurisdiction and address: "{seller_address}"
4. Apply "{governing_law}" to authority and capacity requirements
5. Structure warranties appropriate for this {transaction_type}

**SELLER AUTHORITY WARRANTIES WITH EXTRACTED DATA:**
- Entity Reference: {seller_name} warrants its authority and capacity
- Transaction Scope: Sale of {target_company} shares to {buyer_name}
- Legal Framework: Warranties under {governing_law}
- Corporate Status: {seller_name} is duly organized and existing under {governing_law}
- Address Reference: With registered address at {seller_address}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. Reference the clause library for high-quality clause structures
5. Include all necessary subclauses and conditions with full detail
6. Provide comprehensive coverage of all warranty and representation aspects
7. Include specific authority and capacity frameworks
8. Address all legal and commercial warranty requirements
9. **MANDATORY**: Generate comprehensive, detailed clause content - not summaries

**RULES:**
1. Incorporation and Good Standing
2. Authority to Enter
3. Enforceability
4. No Conflicts
5. Consent Requirements
6. Solvency
7. Limitations
8. OPEN-ENDED GENERATION

MANDATORY ELEMENTS TO COVER:
**Corporate Status:**
- Incorporation and good standing in jurisdiction of incorporation
- Corporate existence and legal capacity
- Compliance with corporate governance requirements

**Authority and Capacity:**
- Authority to enter into SPA and related documents
- Power and capacity to perform obligations
- Proper corporate authorization and approvals

**Enforceability:**
- Enforceability of obligations under applicable law
- Validity and binding nature of agreements
- Compliance with legal requirements

**Conflict Analysis:**
- No conflict with applicable laws
- No conflict with constitutional documents
- No conflict with third-party contracts or agreements

**Consent Requirements:**
- No undisclosed governmental consents required
- No undisclosed third-party consents required
- All necessary consents obtained or not required

**Solvency and Proceedings:**
- Solvency and absence of liquidation proceedings
- Absence of administration or similar proceedings
- No insolvency or enforcement proceedings

Generate comprehensive authority warranties that establish precise legal framework for corporate authority and capacity.
"""

    def get_article_6_clause_6_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.2 - Seller Warranty: Corporate Matters"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior transactional M&A counsel specializing in corporate warranties and complex ownership structures.

**INSTRUCTION:**
Draft Clause 6.2 - SELLER WARRANTY: CORPORATE MATTERS for Article 6 of the Sales Purchase Agreement. This clause must establish comprehensive corporate warranties covering entity existence, share ownership, corporate compliance, and absence of encumbrances or third-party rights.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')}
- Industry: {getattr(analysis, 'industry', 'Relevant Sector')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Applicable Jurisdiction')}
- Corporate Framework: Multi-entity group structure with layered ownership

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. Corporate Existence
2. Share Ownership
3. Encumbrance Free
4. Convertible Instruments
5. Insolvency
6. Compliance
7. Authorizations
8. Temporal Precision
9. OPEN-ENDED GENERATION

MANDATORY ELEMENTS TO COVER:
**Corporate Status:**
- Corporate existence, authority, and good standing of all entities
- Compliance with governing documents and applicable company laws
- Proper corporate structure and organization

**Share Ownership:**
- Seller's full legal and beneficial ownership of shares
- Shares free of encumbrances, liens, or third-party rights
- No undisclosed share certificates or ownership interests

**Convertible Instruments:**
- No convertible instruments or securities
- No third-party rights or options
- No unresolved equity obligations or commitments

**Insolvency and Proceedings:**
- No insolvency or enforcement proceedings
- No liquidation, administration, or similar proceedings
- No bankruptcy or reorganization proceedings

**Corporate Compliance:**
- Compliance with governing documents
- Compliance with applicable company laws
- Proper corporate governance and procedures

**Authorizations and Fees:**
- No unauthorized powers of attorney
- No undisclosed finder's fees or commissions
- Proper authorization for all corporate actions

**Multi-Entity Structure:**
- Address multiple group entities (HoldCo, US NewCo, MUS, MIT, MRG, MSA)
- Layered ownership structure compliance
- Cross-entity relationships and obligations

Generate comprehensive corporate warranties that establish precise legal framework for corporate matters.
"""

    def get_article_6_clause_6_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.3 - Financial Warranty Clause Mapping"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an expert legal AI assistant specialized in financial warranties and disclosures in SPAs.

**INSTRUCTION:**
Draft Clause 6.3 - FINANCIAL CLAUSE MAPPING TABLE for Article 6 of the Sales Purchase Agreement. This clause must establish a comprehensive financial warranty mapping framework.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')}
- Industry: {getattr(analysis, 'industry', 'Relevant Sector')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Applicable Jurisdiction')}
- Financial Framework: Multi-jurisdictional financial compliance and verification

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. Clause Element Mapping
2. Legal Purpose Analysis
3. Data Source Requirements
4. Cross-Reference Integration
5. Metadata Tagging
6. Verification Framework
7. OPEN-ENDED GENERATION

MANDATORY ELEMENTS TO COVER:
**Clause Element Structure:**
- Concise name of sub-clause or concept
- Clear, plain English version preserving legal meaning
- Legal rationale and purpose for each warranty

**Data Source Requirements:**
- Documentary evidence required (audited financials, tax returns, etc.)
- Factual evidence and verification documents
- Third-party confirmations and certifications

**Cross-Reference Integration:**
- Defined terms and related clauses
- Entity references and jurisdictional requirements
- Temporal references and effective dates

**Metadata and Tagging:**
- Entity names (MIT, MRG, MSA, etc.)
- Jurisdictions and applicable laws
- Dates, thresholds, and financial amounts
- Exception categories and limitations

**Verification Requirements:**
- Financial statement verification
- Tax compliance verification
- Regulatory compliance verification
- Third-party confirmation requirements

Generate comprehensive financial warranty mapping that establishes precise framework for financial clause analysis and verification.
"""

    def get_article_6_clause_6_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.4 - Tax Warranty Clause"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an expert legal drafting assistant focused on M&A tax warranties and representations.

**INSTRUCTION:**
Draft Clause 6.4 - TAX WARRANTY CLAUSE for Article 6 of the Sales Purchase Agreement. This clause must establish comprehensive tax warranties.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')}
- Industry: {getattr(analysis, 'industry', 'Relevant Sector')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Applicable Jurisdiction')}
- Tax Framework: Multi-jurisdictional tax compliance and risk allocation

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. Filing Compliance
2. Payment Obligations
3. Penalty Absence
4. Tax Liability Limits
5. Tax Sharing Agreements
6. Record Maintenance
7. Audit Status
8. Residency and Establishments
9. OPEN-ENDED GENERATION

MANDATORY ELEMENTS TO COVER:
**Filing and Compliance:**
- All required Tax Returns, notices, and information filed on time
- All Tax Returns true, complete, and correct
- All Taxes due paid on time including withholding obligations
- No penalties, fines, charges, or interest for last three years

**Tax Liability Framework:**
- No additional Tax liabilities beyond those reflected in Purchase Price
- No Straddle Period Tax liabilities
- Identified Tax Sharing Agreement properly executed and complied with
- Adequate and accurate Tax records and documentation maintained

**Audit and Dispute Status:**
- No Tax audits, disputes, or notices in last three years
- No unfiled Tax jurisdictions
- No other Tax Sharing Agreements or fiscal unities
- No membership in other fiscal groups

**Residency and Establishments:**
- Tax residency only in jurisdiction of incorporation
- No permanent establishments elsewhere
- No events since Accounts Date affecting tax relief
- No deemed disposals or degrouping charges

**VAT and Registration:**
- Proper VAT registration and compliance
- No Tax liability from acquisition/disposal of shares/securities
- No evasion, avoidance, or aggressive tax planning
- All intercompany transactions arm's length and transfer pricing compliant

**US Tax Treatment:**
- {getattr(analysis, 'holdco_entity', '[HOLDCO_ENTITY]')} and {getattr(analysis, 'us_newco_entity', '[US_NEWCO_ENTITY]')} as disregarded entities
- No Section 897(i) elections by any {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}
- No Tax overpayment > USD 1,000,000 on balance sheet

Generate comprehensive tax warranties that establish precise legal framework for tax compliance and risk allocation.
"""

    def get_article_6_clause_6_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.5 - Assets Clause Analysis"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior corporate legal analyst and drafting expert focused on asset transfer warranties.

**INSTRUCTION:**
Draft Clause 6.5 - ASSETS CLAUSE ANALYSIS for Article 6 of the Sales Purchase Agreement. This clause must establish comprehensive asset warranties.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')}
- Industry: {getattr(analysis, 'industry', 'Relevant Sector')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Applicable Jurisdiction')}
- Asset Framework: Multi-jurisdictional asset ownership and transfer requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. Asset Ownership
2. Asset Condition
3. Transferability
4. Encumbrances
5. Intellectual Property
6. Contracts and Agreements
7. Insurance
8. Valuation
9. OPEN-ENDED GENERATION

MANDATORY ELEMENTS TO COVER:
**Asset Ownership and Title:**
- Clear ownership and title to all business assets
- Proper registration and documentation of asset ownership
- No undisclosed ownership interests or claims

**Asset Condition and Functionality:**
- Assets in good condition and working order
- Proper maintenance and servicing of assets
- No material defects or impairments

**Transferability and Restrictions:**
- Assets freely transferable without restrictions
- No third-party consents required for transfer
- No contractual restrictions on asset transfer

**Encumbrances and Liens:**
- Assets free of liens, charges, or encumbrances
- No security interests or pledges
- No undisclosed third-party rights

**Intellectual Property:**
- Clear ownership of all intellectual property
- Proper IP protection and registration
- No IP infringement or disputes

**Contracts and Agreements:**
- All asset-related contracts valid and enforceable
- No material breaches or defaults
- Proper assignment and novation rights

**Insurance and Coverage:**
- Adequate insurance coverage for all assets
- No material insurance claims or disputes
- Proper risk management and coverage

**Valuation and Impairment:**
- Assets properly valued and not impaired
- No material write-downs or impairments
- Accurate financial reporting of asset values

Generate comprehensive asset warranties that establish precise legal framework for asset ownership and transfer.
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