"""
Article 10 - Undertakings Prompts
Ultra-detailed prompts for SPA undertakings clauses with chain prompting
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

class Article10Undertakings:
    """Article 10 - Undertakings clause prompts"""
    
    def get_article_10_clause_10_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.1 - Conduct of Business"""
        
        # Extract business conduct and operational data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        business_operations = structured_fields.get("business_operations", "")
        closing_date = structured_fields.get("closing_date", "[CLOSING_DATE]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in business conduct covenants and operational restrictions in complex transactions. You have extensive experience in drafting comprehensive covenants that ensure business continuity and value preservation between signing and closing.

**INSTRUCTION:**
Draft Clause 10.1 - CONDUCT OF BUSINESS for Article 10 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Business Operations: {business_operations if business_operations else "Standard business operations"}
- Closing Date: {closing_date}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific seller "{seller_name}" in business conduct obligations
2. Apply to operations of "{target_company}" between signing and closing
3. Include buyer "{buyer_name}" consent requirements for material changes
4. Use actual business scope "{business_operations}"
5. Apply period from signing to "{closing_date}"

**BUSINESS CONDUCT UNDERTAKINGS WITH EXTRACTED DATA:**
- Covenant Party: {seller_name} undertakes business conduct obligations
- Target Business: Operations of {target_company}
- Beneficiary: {buyer_name} as acquiring party
- Operational Scope: {business_operations if business_operations else "Ordinary course business operations"}
- Covenant Period: From signing until {closing_date}
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific operational considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international business implications
- Business Framework: Multi-jurisdictional business continuity and value preservation

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all undertaking and covenant aspects
8. Include specific operational and business conduct frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **UNDERTAKING FRAMEWORKS**: Use established undertaking and covenant patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **OPERATIONAL STRUCTURES**: Use proven operational covenant frameworks from clause library
- **BUSINESS CONDUCT PATTERNS**: Apply business conduct restriction patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Operational Covenants**: Establish Buyer obligations to operate Business and {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} in Ordinary Course
2. **Asset Maintenance**: Define maintenance of assets, contracts, and insurance coverage
3. **Cash Management**: Address cash extraction restrictions and insolvency prevention
4. **Consultation Requirements**: Establish regular consultation with Seller and consent procedures
5. **Share Restrictions**: Prohibit transfer of Shares and creation of Encumbrances
6. **Operational Restrictions**: Include all thirty-nine (39) listed operational restrictions
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Seller Operational Covenants:**
- Operate the Business and {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} in the Ordinary Course
- Maintain assets, contracts, and insurance coverage (minimum coverage: {getattr(analysis, 'insurance_minimum', '[INSURANCE_MINIMUM]')})
- Not extract cash/funds in a manner that renders {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} insolvent
- Consult regularly with the Seller; Seller consent not to be unreasonably withheld
- Not transfer any Shares
- Not create any Encumbrance over Shares

**Operational Restrictions:**
- Comply with all thirty-nine (39) listed operational restrictions ((f)(i) through (f)(xxxix))
- Each restriction to be inserted without omission
- Clear compliance and monitoring requirements
- Integration with overall operational framework

**Exceptions and Permitted Activities:**
- Required by Applicable Law
- Buyer provides prior written consent
- In emergency situations (to prevent material harm)
- As otherwise set out in Transaction Documents or Fairly Disclosed

**Cash Movement Provisions:**
- Permitted intra-group cash movements up to {getattr(analysis, 'cash_movement_limit', '[CASH_MOVEMENT_LIMIT]')} aggregate
- Must comply with specified conditions
- Does not trigger material adverse effect or insolvency risk
- Clear documentation and approval requirements



Generate comprehensive business conduct framework that establishes precise operational restrictions and value preservation mechanisms.
"""

    def get_article_10_clause_10_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.2 - Restrictive Covenants"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in restrictive covenants and non-compete provisions in complex transactions. You have extensive experience in drafting comprehensive restrictive covenants that protect business value and prevent competitive interference.

**INSTRUCTION:**
Draft Clause 10.2 - RESTRICTIVE COVENANTS for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive restrictive covenants, including non-solicitation, non-competition, non-disparagement, and enforcement mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex restrictive covenant requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific competitive considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international enforcement implications
- Restrictive Framework: Multi-jurisdictional non-compete and non-solicitation protection

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Non-Solicitation**: Establish Seller, Guarantor, and Affiliates restrictions on Key Employees
2. **Non-Competition**: Define comprehensive non-competition restrictions for 3 years
3. **Non-Disparagement**: Address disparagement restrictions and mutual obligations
4. **Market Restrictions**: Establish resale restrictions into specified Markets
5. **Exceptions**: Define permitted activities and carve-outs
6. **Enforcement**: Address validity, modification, and enforceability mechanisms
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Non-Solicitation Framework:**
- Seller, Guarantor, and Affiliates shall not solicit Key Employees or senior managers for {getattr(analysis, 'non_solicitation_period', '[NON_SOLICITATION_PERIOD]')} post-Closing
- Period of 2 years post-Closing
- Clear definition of solicitation and prohibited conduct
- Integration with employment framework

**Non-Competition Restrictions:**
- For {getattr(analysis, 'non_compete_period', '[NON_COMPETE_PERIOD]')}, Seller, Guarantor, and Affiliates shall not:
  - Compete with the Business
  - Interfere with Business customers or suppliers
  - Disparage the Buyer, {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}, or Transactions
  - Encourage third parties to engage in restricted conduct
  - Resell Products into restricted Markets

**Buyer Non-Disparagement:**
- Buyer agrees to non-disparagement of Seller and Affiliates for {getattr(analysis, 'non_disparagement_period', '[NON_DISPARAGEMENT_PERIOD]')} post-Closing
- Mutual protection and balanced restrictions
- Clear scope and duration limitations

**Permitted Exceptions:**
- Good faith sale of products
- Securities investments not exceeding agreed thresholds
- Independent third-party conduct not caused or encouraged by restricted party
- Clear exception criteria and documentation

**Enforcement and Modification:**
- If any covenant is found invalid/unenforceable:
  - Remaining provisions remain valid
  - Court may modify duration, scope, or geography to preserve enforceability
- Clear enforcement mechanisms and remedies

Generate comprehensive restrictive covenant framework that establishes precise protection mechanisms and enforcement procedures.
"""

    def get_article_10_clause_10_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.3 - Access to Information"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in information access and document retention in complex transactions. You have extensive experience in drafting comprehensive provisions for post-closing information access and cooperation.

**INSTRUCTION:**
Draft Clause 10.3 - ACCESS TO INFORMATION for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for information access, including record retention, copying rights, assistance obligations, and reciprocal access.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex information access requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific data considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international data implications
- Information Framework: Multi-jurisdictional information access and retention

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Seller Obligations**: Establish 7-year access obligations for non-Transferred records
2. **Copying Rights**: Define copying permissions and cost allocation
3. **Assistance Requirements**: Address audit and investigation support
4. **Reciprocal Access**: Establish Buyer obligations for Transferred Business records
5. **Legal Compliance**: Address Applicable Law restrictions and data protection
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Seller Access Obligations:**
- For {getattr(analysis, 'record_access_period', '[RECORD_ACCESS_PERIOD]')}, Seller must:
  - Give Buyer access to non-Transferred records relevant to the Business
  - Permit copying at Buyer's expense
  - Provide reasonable assistance for audits or investigations
  - Subject to Applicable Law (e.g., data redactions)

**Buyer Reciprocal Obligations:**
- Buyer must:
  - Provide reciprocal access to records of Transferred Businesses or Remaining Business Operations
  - Access for Seller's legal/regulatory needs
  - Permit Seller to copy documents at Seller's expense
  - Assist in defending legal proceedings
  - Subject to Applicable Law

**Data Protection and Compliance:**
- Subject to Applicable Law requirements
- Data redactions and privacy protections
- Clear compliance procedures and documentation
- Integration with data protection framework

**Cost Allocation:**
- Buyer bears copying costs for Seller records
- Seller bears copying costs for Buyer records
- Clear cost allocation and reimbursement mechanisms
- Documentation and substantiation requirements

Generate comprehensive information access framework that establishes precise mechanisms for post-closing information cooperation.
"""

    def get_article_10_clause_10_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.4 - Discharge of Director Liability"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in corporate governance and director liability in complex transactions. You have extensive experience in drafting comprehensive provisions for director discharge and liability protection.

**INSTRUCTION:**
Draft Clause 10.4 - DISCHARGE OF DIRECTOR LIABILITY for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for director discharge, including AGM proposals, liability protection, and enforcement rights.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex director liability requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific governance considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international governance implications
- Governance Framework: Multi-jurisdictional director protection and discharge mechanisms

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Discharge Proposals**: Establish Buyer obligation to propose discharge for Resigning Directors
2. **AGM Timing**: Define first and second AGM discharge proposals
3. **Auditor Recommendations**: Address negative recommendations by statutory auditors
4. **Liability Protection**: Prohibit claims against Resigning Directors except for fraud
5. **Enforcement Rights**: Establish direct enforcement rights for Resigning Directors
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Discharge Proposal Framework:**
- Buyer must propose discharge for Resigning Directors of {getattr(analysis, 'jurisdiction_entities', '[JURISDICTION_ENTITIES]')}
- At the first AGM post-Closing ({getattr(analysis, 'first_agm_date', '[FIRST_AGM_DATE]')})
- And again at the second AGM ({getattr(analysis, 'second_agm_date', '[SECOND_AGM_DATE]')}) if not discharged earlier
- Unless there is a negative recommendation by statutory auditors

**Liability Protection:**
- Buyer shall not bring or allow any claims against Resigning Directors for pre-Closing conduct
- Exception for fraud only
- Clear protection scope and limitations
- Integration with overall liability framework

**Enforcement Mechanisms:**
- Clause is directly enforceable by the Resigning Directors against the Buyer
- Clear enforcement procedures and remedies
- Integration with corporate governance framework
- Coordination with AGM processes

**Timing and Coordination:**
- Clear AGM timing and proposal procedures
- Coordination with statutory auditor requirements
- Integration with overall transaction timeline
- Compliance with corporate law requirements

Generate comprehensive director protection framework that establishes precise discharge and liability protection mechanisms.
"""

    def get_article_10_clause_10_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.5 - Release of Guarantees"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in guarantee arrangements and liability release mechanisms in complex transactions. You have extensive experience in drafting comprehensive provisions for guarantee release and indemnification.

**INSTRUCTION:**
Draft Clause 10.5 - RELEASE OF GUARANTEES for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for guarantee release, including notification, release efforts, and indemnification obligations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex guarantee requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific guarantee considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international guarantee implications
- Guarantee Framework: Multi-jurisdictional guarantee release and protection

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Seller Notification**: Establish Seller obligation to notify Buyer of relevant guarantees
2. **Buyer Release Efforts**: Define Buyer obligation to procure releases post-Closing
3. **Seller Indemnification**: Address Seller indemnification for post-Closing breaches
4. **Reciprocal Obligations**: Establish Seller release efforts for Buyer guarantees
5. **Indemnification Framework**: Define comprehensive indemnification obligations
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Seller Notification and Buyer Release:**
- Seller must notify Buyer of guarantees related to:
  - {getattr(analysis, 'included_assets', '[INCLUDED_ASSETS]')}, {getattr(analysis, 'included_liabilities', '[INCLUDED_LIABILITIES]')}, {getattr(analysis, 'business_name', '[BUSINESS_NAME]')}
- Buyer must use commercially reasonable efforts to procure releases post-Closing
- If not released, Buyer shall indemnify Seller for losses due to post-Closing breaches

**Seller Release Obligations:**
- Seller must use commercially reasonable efforts to release Buyer from:
  - Guarantees related to {getattr(analysis, 'excluded_assets', '[EXCLUDED_ASSETS]')}, {getattr(analysis, 'excluded_liabilities', '[EXCLUDED_LIABILITIES]')}, {getattr(analysis, 'remaining_business_operations', '[REMAINING_BUSINESS_OPERATIONS]')}
- If not released, Seller shall indemnify Buyer for post-Closing breaches

**Effort Standards:**
- Commercially reasonable efforts requirement
- Clear effort standards and documentation
- Timeline and notification requirements
- Integration with overall guarantee framework

**Indemnification Framework:**
- Clear indemnification triggers and obligations
- Loss calculation and documentation requirements
- Integration with overall indemnification structure
- Coordination with other protection mechanisms

Generate comprehensive guarantee release framework that establishes precise release and indemnification mechanisms.
"""

    def get_article_10_clause_10_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.6 - No Contact"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in business interference and contact restrictions in complex transactions. You have extensive experience in drafting comprehensive provisions for preventing unauthorized business contact and interference.

**INSTRUCTION:**
Draft Clause 10.6 - NO CONTACT for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for contact restrictions, including customer/supplier contact limitations and access provisions.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex contact restriction requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific business relationship considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international business implications
- Contact Framework: Multi-jurisdictional contact restrictions and access provisions

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Buyer Contact Restrictions**: Establish Buyer restrictions on customer/supplier contact
2. **Ordinary Course Exception**: Define Ordinary Course and non-Transaction contact
3. **Seller Access Obligations**: Establish Seller obligation to provide access
4. **Access Scope**: Define business records, employees, and document access
5. **Cost Allocation**: Address cost allocation and management restrictions
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Buyer Contact Restrictions:**
- Buyer may not contact:
  - {getattr(analysis, 'counterparty_list', '[COUNTERPARTY_LIST]')} before Closing unless:
    - In Ordinary Course
    - Not related to the Transactions
- Clear restriction scope and exceptions

**Seller Access Obligations:**
- Seller must provide Buyer access (if reasonably available) to:
  - {getattr(analysis, 'business_records', '[BUSINESS_RECORDS]')}
  - {getattr(analysis, 'employees_and_documents', '[EMPLOYEES_AND_DOCUMENTS]')} for:
    - Integration
    - Financing/syndication
    - TSA planning
- Buyer bears cost
- Subject to Applicable Law, with no right to instruct/interfere with {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} management

**Ordinary Course Exception:**
- Clear definition of Ordinary Course activities
- Non-Transaction related contact permitted
- Documentation and substantiation requirements
- Integration with overall business framework

**Management and Control:**
- No right to instruct/interfere with {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} management
- Clear authority and control limitations
- Integration with overall governance framework
- Coordination with operational requirements

Generate comprehensive contact restriction framework that establishes precise limitations and access mechanisms.
"""

    def get_article_10_clause_10_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.7 - Further Assurances"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in post-closing obligations and implementation mechanisms in complex transactions. You have extensive experience in drafting comprehensive provisions for further assurances and implementation cooperation.

**INSTRUCTION:**
Draft Clause 10.7 - FURTHER ASSURANCES for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for further assurances, including document execution, certificate delivery, and implementation cooperation.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex implementation requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific implementation considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international implementation implications
- Implementation Framework: Multi-jurisdictional further assurances and cooperation

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Obligation Scope**: Establish comprehensive further assurances obligations
2. **Parties Covered**: Include all Parties and their Affiliates including Local Transferors/Transferees
3. **Required Actions**: Define document execution, certificate delivery, and acts performance
4. **Timing**: Address before, at, and after Closing obligations
5. **Limitations**: Subject to Transaction Documents and Applicable Law
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Comprehensive Obligation:**
- Each Party and their Affiliates (including {getattr(analysis, 'local_transferors', '[LOCAL_TRANSFERORS]')}/{getattr(analysis, 'local_transferees', '[LOCAL_TRANSFEREES]')}) shall:
  - Execute documents
  - Deliver certificates
  - Perform acts reasonably necessary to implement the Transaction and Carve-Out Transactions

**Timing Framework:**
- This obligation applies:
  - Before
  - At, and
  - After Closing
- Clear timing requirements and coordination

**Subject to Limitations:**
- Subject to:
  - Transaction Documents and
  - Applicable Law
- Clear limitation scope and compliance requirements

**Implementation Scope:**
- Reasonably necessary acts for implementation
- Integration with Transaction and Carve-Out Transactions
- Clear scope definition and coordination
- Integration with overall implementation framework

Generate comprehensive further assurances framework that establishes precise implementation cooperation mechanisms.
"""

    def get_article_10_clause_10_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.8 - Financing Cooperation"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in financing cooperation and due diligence support in complex transactions. You have extensive experience in drafting comprehensive provisions for financing support and cooperation obligations.

**INSTRUCTION:**
Draft Clause 10.8 - FINANCING COOPERATION for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for financing cooperation, including updates, access, and support obligations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex financing requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific financing considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international financing implications
- Financing Framework: Multi-jurisdictional financing cooperation and support

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Cooperation Period**: Establish Seller cooperation until Closing
2. **Update Obligations**: Define monthly financial and operational updates
3. **Access Requirements**: Address access to accounts, management, and diligence data
4. **Security Support**: Facilitate security documents effective only if Closing occurs
5. **Compliance Support**: Support KYC/AML compliance
6. **Limitations**: Subject to Schedule, Applicable Law, and confidentiality
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Cooperation Framework:**
- Seller must cooperate with Buyer's financing needs until Closing, including:
  - Monthly financial and operational updates
- Clear cooperation scope and timing

**Cooperation Scope:**
- "Cooperation" includes:
  - Access to:
    - {getattr(analysis, 'audited_accounts', '[AUDITED_ACCOUNTS]')}
    - {getattr(analysis, 'unaudited_accounts', '[UNAUDITED_ACCOUNTS]')}
    - {getattr(analysis, 'management', '[MANAGEMENT]')}
    - {getattr(analysis, 'customary_diligence_data', '[CUSTOMARY_DILIGENCE_DATA]')}
  - Facilitate security documents, effective only if Closing occurs
  - Support KYC/AML compliance

**Subject to Limitations:**
- Cooperation subject to:
  - Schedule 10.8.1
  - Applicable Law
  - Buyer's non-disclosure agreements
- Clear limitation scope and compliance requirements

**Security and Effectiveness:**
- Security documents effective only if Closing occurs
- Clear effectiveness conditions and coordination
- Integration with overall financing framework
- Risk mitigation and protection mechanisms

Generate comprehensive financing cooperation framework that establishes precise support and access mechanisms.
"""

    def get_article_10_clause_10_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.9 - Waiver of Claims"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in claim waivers and release mechanisms in complex transactions. You have extensive experience in drafting comprehensive provisions for claim waivers and indemnification protection.

**INSTRUCTION:**
Draft Clause 10.9 - WAIVER OF CLAIMS for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for claim waiver, including scope, exceptions, breach consequences, and enforcement rights.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex claim waiver requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific claim considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international claim implications
- Claim Framework: Multi-jurisdictional claim waiver and protection

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Waiver Scope**: Establish comprehensive waiver of all claims by Seller
2. **Claim Types**: Cover known/unknown, past/future claims
3. **Protected Parties**: Include {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}, Directors, Officers, Employees
4. **Exceptions**: Define exceptions for Transaction Document or Commercial Contract breaches
5. **Breach Consequences**: Address indemnification and cash payout obligations
6. **Enforcement Rights**: Establish independent enforcement rights
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Comprehensive Waiver:**
- Seller (on behalf of itself and Affiliates) irrevocably waives:
  - All claims (known/unknown, past/future) against {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} or their:
    - Directors
    - Officers
    - Employees
- Clear waiver scope and irrevocability

**Waiver Exceptions:**
- Except for:
  - Breaches of Transaction Documents or Commercial Contracts
- Clear exception scope and documentation

**Breach Consequences:**
- If Seller breaches this:
  - Must indemnify Buyer and {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} for Losses
  - Immediate cash payout if adjudicated or agreed
- Clear breach consequences and remedies

**Enforcement Rights:**
- Respective directors/officers/employees have independent enforcement rights
- Clear enforcement mechanisms and procedures
- Integration with overall protection framework
- Coordination with indemnification structure

Generate comprehensive claim waiver framework that establishes precise protection and enforcement mechanisms.
"""

    def get_article_10_clause_10_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.10 - Termination of Affiliate Agreements"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in intercompany agreement termination and settlement mechanisms in complex transactions. You have extensive experience in drafting comprehensive provisions for affiliate agreement termination and balance settlement.

**INSTRUCTION:**
Draft Clause 10.10 - TERMINATION OF AFFILIATE AGREEMENTS for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for affiliate agreement termination, including payment, discharge, balance settlement, and tax arrangements.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex affiliate agreement requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific intercompany considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international agreement implications
- Agreement Framework: Multi-jurisdictional affiliate agreement termination and settlement

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Agreement Termination**: Establish termination of all intercompany agreements at or before Closing
2. **Payment and Discharge**: Address payment and discharge obligations
3. **Survival Exceptions**: Define agreements allowed to survive or carved out
4. **Balance Settlement**: Establish settlement of intercompany balances
5. **Tax Arrangements**: Address Tax Sharing Agreement and VAT group termination
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Agreement Termination Framework:**
- At or before Closing:
  - All intercompany agreements between {getattr(analysis, 'remaining_group', '[REMAINING_GROUP]')} and {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} are:
    - Paid
    - Discharged
- Except as expressly allowed to survive or carved out (e.g., Ancillary Agreements, Commercial Contracts)

**Balance Settlement:**
- All intercompany balances between:
  - {getattr(analysis, 'seller_group', '[SELLER_GROUP]')} ↔ {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}
  - Among {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}
- Shall be settled/eliminated per Seller's direction
- Cannot create new {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} Liabilities
- AARO system accounts and cash management carve-outs are excluded

**Tax Arrangements:**
- Tax Sharing Agreement and VAT group between {getattr(analysis, 'tax_group_parties', '[TAX_GROUP_PARTIES]')}:
  - Must be terminated ≥{getattr(analysis, 'tax_termination_days', '[TAX_TERMINATION_DAYS]')} Business Days pre-Closing
  - All group balances to be settled pre-Closing
- Clear timing and settlement requirements

**Survival and Carve-Outs:**
- Express survival of Ancillary Agreements and Commercial Contracts
- Clear carve-out mechanisms and documentation
- Integration with overall agreement framework
- Coordination with transaction structure

Generate comprehensive affiliate agreement termination framework that establishes precise termination and settlement mechanisms.
"""

    def get_article_10_clause_10_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.11 - Antitrust"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in antitrust and merger control compliance in complex transactions. You have extensive experience in drafting comprehensive provisions for antitrust filings and regulatory compliance.

**INSTRUCTION:**
Draft Clause 10.11 - ANTITRUST for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for antitrust compliance, including filing obligations, regulatory submissions, and compliance requirements.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex antitrust requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international antitrust implications
- Antitrust Framework: Multi-jurisdictional antitrust compliance and regulatory submissions

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Buyer Responsibility**: Establish Buyer and Affiliates sole responsibility for antitrust compliance
2. **Filing Obligations**: Define all antitrust, merger control filings, and regulatory submissions
3. **Jurisdiction Coverage**: Address compliance in any jurisdiction
4. **Trigger Mechanisms**: Cover law, request, or operation of law triggers
5. **Compliance Requirements**: Ensure timely and complete compliance
6. **Integration**: Apply Clause {getattr(analysis, 'antitrust_integration_clause', '[ANTITRUST_INTEGRATION_CLAUSE]')} mutatis mutandis
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Buyer Responsibility Framework:**
- Buyer (and its Affiliates) are solely responsible for:
  - All antitrust, merger control filings, and similar regulatory submissions in any jurisdiction
  - Whether triggered by law, request, or operation of law
- Clear responsibility allocation and scope

**Compliance Obligations:**
- Buyer must ensure timely and complete compliance with such filings
- Obligation extends to:
  - Affiliates
  - All conditions precedent for regulatory approvals
- Clear compliance standards and requirements

**Integration and Coordination:**
- Clause {getattr(analysis, 'antitrust_integration_clause', '[ANTITRUST_INTEGRATION_CLAUSE]')} applies mutatis mutandis
- Integration with overall regulatory framework
- Coordination with conditions precedent
- Consistency with other compliance mechanisms

**Jurisdictional Coverage:**
- Compliance in any jurisdiction
- Clear jurisdictional scope and requirements
- Integration with international regulatory framework
- Coordination with local law requirements

Generate comprehensive antitrust framework that establishes precise compliance and regulatory submission mechanisms.
"""

    def get_article_10_clause_10_12_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.12 - US Employee Benefits"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in employee benefits and benefit plan transitions in complex transactions. You have extensive experience in drafting comprehensive provisions for benefit plan establishment and transition arrangements.

**INSTRUCTION:**
Draft Clause 10.12 - US EMPLOYEE BENEFITS for Article 10 of the Sales Purchase Agreement. This clause must establish comprehensive framework for US employee benefits, including plan options, transition arrangements, and cost allocation.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', 'Share Purchase')} with complex benefit requirements
- Industry: {getattr(analysis, 'industry', 'Technology')} sector with specific benefit considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')} with international benefit implications
- Benefit Framework: Multi-jurisdictional benefit plan establishment and transition

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Seller Options**: Establish Seller options for benefit plan arrangements
2. **Plan Options**: Define three benefit plan options with Comparable Benefits requirement
3. **Consultation**: Address consultation with Buyer and notification requirements
4. **Buyer Obligations**: Define Buyer obligations for plan launch and reimbursement
5. **Seller Liability**: Address Seller liability for pre-Closing and transition periods
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Seller Benefit Options:**
- Seller may:
  - Establish new {getattr(analysis, 'us_newco_entity', '[US_NEWCO_ENTITY]')}
  - Extend participation in {getattr(analysis, 'mus_plans', '[MUS_PLANS]')} through {getattr(analysis, 'mus_plan_end_year', '[MUS_PLAN_END_YEAR]')}
  - Combine options (ii) and COBRA
- All options must provide Comparable Benefits

**Consultation and Notification:**
- Seller must:
  - Consult with Buyer
  - Provide written notice within {getattr(analysis, 'benefit_notice_period', '[BENEFIT_NOTICE_PERIOD]')} of Agreement date
- Clear consultation and notification requirements

**Buyer Obligations:**
- If Seller uses option (ii) or (iii):
  - Buyer must:
    - Launch {getattr(analysis, 'us_newco_entity', '[US_NEWCO_ENTITY]')} by {getattr(analysis, 'benefit_launch_date', '[BENEFIT_LAUNCH_DATE]')}
    - Reimburse Seller for benefits provided from Closing to {getattr(analysis, 'benefit_transition_date', '[BENEFIT_TRANSITION_DATE]')}
- Clear obligation scope and timing

**Seller Liability Framework:**
- Seller remains liable for:
  - Pre-Closing plan implementation and MUS plan administration
- Seller is not liable for premiums or ongoing benefit costs after transition
- Clear liability scope and limitations

Generate comprehensive US employee benefits framework that establishes precise plan transition and cost allocation mechanisms.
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