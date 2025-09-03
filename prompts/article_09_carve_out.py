"""
Article 9 - The Carve Out of the Business Prompts
Ultra-detailed prompts for SPA carve-out clauses with chain prompting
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

class Article09CarveOut:
    """Article 9 - Carve Out clause prompts"""
    
    def get_article_9_clause_9_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.1 - General Principles"""
        
        # Extract carve-out and business separation data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        carve_out_entities = structured_fields.get("carve_out_entities", "")
        carve_out_plan = structured_fields.get("carve_out_plan", "")
        closing_date = structured_fields.get("closing_date", "[CLOSING_DATE]")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in complex carve-out transactions and business separation frameworks. You have extensive experience in drafting comprehensive carve-out provisions that ensure smooth business separation and integration across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 9.1 - GENERAL PRINCIPLES for Article 9 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Carve-Out Entities: {carve_out_entities if carve_out_entities else "As detailed in carve-out plan"}
- Carve-Out Plan: {carve_out_plan if carve_out_plan else "Step plan for business separation"}
- Closing Date: {closing_date}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific parties "{seller_name}" and "{buyer_name}" in carve-out obligations
2. Apply to separation of "{target_company}" business operations
3. Include carve-out entity framework "{carve_out_entities}"
4. Reference carve-out plan "{carve_out_plan}" for implementation
5. Apply "{governing_law}" to separation procedures and obligations

**CARVE-OUT GENERAL PRINCIPLES WITH EXTRACTED DATA:**
- Parties: {seller_name} and {buyer_name} cooperation in business separation
- Target Business: Carve-out of {target_company} operations
- Separation Framework: {carve_out_plan if carve_out_plan else "Systematic business separation process"}
- Implementation: Carve-out completion by {closing_date}
- Legal Compliance: Under {governing_law} carve-out framework

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Cooperation Obligation**: Establish obligation to cooperate in executing Carve-Out per Carve-Out Step Plan
2. **Performance Duties**: Define designated actions, information sharing, and resource allocation
3. **Plan Updates**: Address good faith updates to Carve-Out Step Plan for new developments
4. **Cost Allocation**: Establish clear cost allocation framework for different activity types
5. **Escalation Procedures**: Define dispute escalation through Committee, CEOs, and Expert
6. **Recovery Rights**: Address cost recovery mechanisms and Purchase Price Adjustment
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Cooperation Framework:**
- Buyer and Seller cooperation to execute Carve-Out per Carve-Out Step Plan
- Performance of designated actions by each Party
- Sharing of relevant information and data
- Allocation of appropriate personnel and resources
- Granting of necessary approvals in timely manner

**Plan Management:**
- Parties must update Carve-Out Step Plan in good faith if required by new developments
- Continuous monitoring and adjustment of separation activities
- Integration activities coordination and planning

**Cost Allocation Framework:**
- Seller pays 100% of Separation Costs
- Seller pays first {getattr(analysis, 'shared_cost_threshold', '[SHARED_COST_THRESHOLD]')} of Shared Carve-Out Costs
- Thereafter, Shared Carve-Out Costs split Seller {getattr(analysis, 'shared_cost_split_seller', '[SHARED_COST_SPLIT_SELLER]')} / Buyer {getattr(analysis, 'shared_cost_split_buyer', '[SHARED_COST_SPLIT_BUYER]')}
- Buyer pays 100% of Integration Costs
- No Party reimburses the other's third-party costs unless stated

**Dispute Resolution:**
- Disputes escalate through Carve-Out Committee
- Escalation to Parties' CEOs if Committee cannot resolve
- Final escalation to Carve-Out Expert
- Carve-Out Expert not an arbitrator
- Expert must give decision in {getattr(analysis, 'expert_decision_timeline', '[EXPERT_DECISION_TIMELINE]')}
- Binding unless manifest error

**Recovery Mechanisms:**
- Seller can recover certain costs from Buyer via invoice
- Purchase Price Adjustment mechanisms for cost recovery
- Clear documentation and substantiation requirements

Generate comprehensive general principles that establish precise framework for business carve-out execution.
"""

    def get_article_9_clause_9_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.2 - Carve-Out Committee"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in governance structures and committee frameworks for complex carve-out transactions. You have extensive experience in establishing joint governance bodies that ensure effective oversight and coordination of business separation activities.

**INSTRUCTION:**
Draft Clause 9.2 - CARVE-OUT COMMITTEE for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive governance framework for the Carve-Out Committee, including establishment, representatives, resources, confidentiality, and meeting procedures.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Governance Framework: Multi-jurisdictional committee oversight and coordination

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Committee Establishment**: Establish jointly established governance body for Carve-Out oversight
2. **Representatives**: Define Seller and Buyer representatives with specific individuals
3. **Resources and Continuity**: Address senior personnel assignment and resource allocation
4. **Confidentiality**: Establish NDA obligations and cost allocation
5. **Meetings and Communication**: Define meeting frequency, agenda preparation, and reporting
6. **Replacement Rights**: Address right to replace Committee members with continuity expectations
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Committee Establishment:**
- Jointly established governance body to oversee Carve-Out Step Plan execution
- Clear mandate and authority for Committee decisions
- Integration with overall transaction governance

**Representatives:**
- Seller representative: {getattr(analysis, 'seller_representative', '[SELLER_REPRESENTATIVE]')}
- Buyer representative: {getattr(analysis, 'buyer_representative', '[BUYER_REPRESENTATIVE]')}
- Clear designation of primary and alternate representatives
- Authority to make binding decisions on behalf of respective Parties

**Resources and Continuity:**
- Each Party to assign senior personnel to Committee
- Allocation of sufficient resources for Committee activities
- Right to replace Committee members with appropriate notice
- Continuity expected in Committee operations and decision-making

**Confidentiality and Cost:**
- NDA obligations apply to all Committee activities
- Each Party bears its own participation costs
- Confidentiality protocols for sensitive information sharing
- Data protection and privacy compliance

**Meetings and Communication:**
- Meetings every {getattr(analysis, 'committee_meeting_frequency', '[COMMITTEE_MEETING_FREQUENCY]')}
- Seller prepares agenda for each meeting
- Updates include status, costs, changes, and new actions
- Summary report after each meeting
- Communication protocols for urgent matters

**Decision-Making Framework:**
- Consensus-based decision-making where possible
- Escalation procedures for unresolved matters
- Documentation and record-keeping requirements
- Authority limits and escalation triggers

Generate comprehensive committee framework that establishes precise governance structure for carve-out oversight.
"""

    def get_article_9_clause_9_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.3 - The Carve-Out Transactions"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in complex transaction execution and asset transfer mechanisms in carve-out deals. You have extensive experience in structuring sophisticated transaction frameworks that ensure proper legal and economic transfer of business assets and liabilities.

**INSTRUCTION:**
Draft Clause 9.3 - THE CARVE-OUT TRANSACTIONS for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for execution of carve-out transactions, including execution obligations, conditions, timing, and closing mechanics.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Transaction Framework: Multi-jurisdictional asset and liability transfer requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Execution Obligation**: Establish Seller obligation to carry out transactions per Carve-Out Step Plan
2. **Transaction Definition**: Define Carve-Out Transactions as transfer of Included Assets and Liabilities
3. **Conditions**: Address compliance with Applicable Law and use of appended forms
4. **Timing**: Establish post-Signing, pre-Long Stop Date execution window
5. **Closing Mechanics**: Define execution, exchange, and transfer of legal/economic title
6. **Fallback Procedures**: Address illegal action scenarios and substitute structures
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Execution Framework:**
- Seller to carry out transactions per Carve-Out Step Plan and Conditions Precedent
- Clear obligation to execute all required carve-out transactions
- Compliance with all legal and regulatory requirements

**Transaction Definition:**
- Carve-Out Transactions = transfer of Included Assets and Liabilities via Carve-Out Documents
- Comprehensive definition covering all transfer types
- Integration with defined terms and schedules

**Transfer Conditions:**
- Transfers must follow Applicable Law
- Use of appended forms and documentation
- Transfers on an "As Is Basis"
- Compliance with corporate structure requirements

**Timing and Mechanics:**
- Post-Signing execution window
- Pre-Long Stop Date completion requirement
- Execution, exchange, and transfer of legal/economic title
- Corporate structure as per {getattr(analysis, 'corporate_structure_schedule', '[CORPORATE_STRUCTURE_SCHEDULE]')}

**Fallback and Contingency:**
- Carve-Out Obstacle procedures for illegal actions
- Substitute with functionally equivalent structure
- Reverse Transfers addressed post-signing
- Invalid Transfers replacement mechanisms

**Claims and Integration:**
- All Carve-Out Document claims handled under the SPA
- Integration with overall transaction claims framework
- Cross-reference to relevant SPA provisions

Generate comprehensive transaction framework that establishes precise execution mechanics for carve-out transactions.
"""

    def get_article_9_clause_9_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.4 - Wrong Pocketing, etc."""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in post-closing adjustments and correction mechanisms in complex carve-out transactions. You have extensive experience in drafting comprehensive frameworks for addressing missed transfers, wrong pocketing, and post-closing corrections.

**INSTRUCTION:**
Draft Clause 9.4 - WRONG POCKETING, ETC. for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for addressing missed or incorrect transfers, including correction mechanisms, timing, and receipt handling.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Adjustment Framework: Multi-jurisdictional post-closing correction mechanisms

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Missed Transfers**: Address "Additional Assets" or "Liabilities" that must be corrected
2. **Wrong Transfers**: Establish reverse transfer mechanisms with no extra consideration
3. **Timing Window**: Define {getattr(analysis, 'correction_timeline', '[CORRECTION_TIMELINE]')} window post-Closing for such claims
4. **Receipt Handling**: Address proceeds belonging to the other Party
5. **Transaction Integration**: Include such Transfers as part of defined "Transactions"
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Correction Framework:**
- Missed or wrong transfers must be corrected
- "Additional Assets" or "Liabilities" identification and transfer
- Reverse incorrect transfers with no extra consideration
- Clear correction procedures and documentation

**Timing and Claims:**
- {getattr(analysis, 'correction_timeline', '[CORRECTION_TIMELINE]')} window post-Closing for such claims
- Clear notification and claim procedures
- Evidence and substantiation requirements
- Statute of limitations and claim deadlines

**Receipt and Proceeds:**
- Party receiving proceeds belonging to the other must transfer them
- Clear identification of ownership and entitlement
- Transfer mechanisms and timing
- Documentation and accounting requirements

**Transaction Integration:**
- Such Transfers form part of defined "Transactions"
- Integration with overall transaction framework
- Cross-reference to relevant SPA provisions
- Consistency with other transfer mechanisms

**Documentation and Evidence:**
- Clear documentation requirements for corrections
- Evidence standards for missed or wrong transfers
- Audit trail and record-keeping obligations
- Reporting and notification procedures

Generate comprehensive correction framework that establishes precise mechanisms for addressing missed or incorrect transfers.
"""

    def get_article_9_clause_9_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.5 - Transfer of Contracts"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in contract transfer mechanisms and third-party consent frameworks in complex carve-out transactions. You have extensive experience in structuring sophisticated contract transfer provisions that ensure smooth transition of business contracts.

**INSTRUCTION:**
Draft Clause 9.5 - TRANSFER OF CONTRACTS for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for transfer of contracts, including automatic transfer, third-party consents, negotiation roles, and transfer fees.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Contract Framework: Multi-jurisdictional contract transfer and consent requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Automatic Transfer**: Establish automatic transfer of Included Contracts without third-party consent
2. **Third-Party Consents**: Address commercially reasonable efforts to obtain consents
3. **Negotiation Role**: Define who negotiates with third parties
4. **Transfer Fees**: Establish Seller responsibility for transfer fees
5. **Material Contracts**: Address special treatment for Material Contracts
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Automatic Transfer Framework:**
- Included Contracts without third-party consent transfer at Carve-Out Closing
- Clear identification of contracts subject to automatic transfer
- Legal and economic transfer mechanics
- Integration with overall transaction framework

**Third-Party Consent Process:**
- Each Party uses commercially reasonable efforts to obtain consents
- Special focus on Material Contracts
- Consent request procedures and documentation
- Timeline and notification requirements

**Negotiation and Leadership:**
- Buyer and Seller agree on who negotiates with third parties
- Seller leads by default if no agreement reached
- Clear communication and coordination protocols
- Authority and decision-making framework

**Transfer Fees and Costs:**
- Seller pays transfer fees (not commercial renegotiation costs)
- Clear distinction between transfer fees and other costs
- Cost allocation and reimbursement mechanisms
- Documentation and substantiation requirements

**Material Contract Treatment:**
- Special procedures for Material Contracts
- Enhanced consent efforts for material agreements
- Risk mitigation and fallback procedures
- Integration with materiality thresholds

Generate comprehensive contract transfer framework that establishes precise mechanisms for contract transition.
"""

    def get_article_9_clause_9_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.6 - Shared Contracts"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in shared contract arrangements and horizontal separation frameworks in complex carve-out transactions. You have extensive experience in structuring sophisticated provisions for handling contracts that serve both the business being sold and the remaining group.

**INSTRUCTION:**
Draft Clause 9.6 - SHARED CONTRACTS for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for handling shared contracts, including separation efforts, buyer cooperation, transfer fees, and fallback arrangements.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Shared Contract Framework: Multi-jurisdictional contract separation and management

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Separation Efforts**: Establish Seller obligation to seek horizontal separation for Shared Contracts
2. **Buyer Cooperation**: Address Buyer support for KYC/AML requirements
3. **Transfer Fees**: Establish Seller responsibility for transfer fees
4. **Fallback Model**: Define surrogacy model if no split possible
5. **Term Expiry**: Address contract expiry and renewal provisions
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Separation Framework:**
- Seller to seek horizontal separation for Shared Contracts between {getattr(analysis, 'seller_group_entities', '[SELLER_GROUP_ENTITIES]')} and Remaining Group
- Carve-Out Committee may override separation decisions
- Clear separation procedures and documentation
- Integration with overall separation strategy

**Buyer Cooperation:**
- Buyer must support KYC/AML as required
- Cooperation in separation efforts and documentation
- Information sharing and coordination protocols
- Compliance with regulatory requirements

**Transfer Fee Allocation:**
- Seller pays transfer fees
- Clause 9.5.4 applies to transfer fee arrangements
- Clear cost allocation and reimbursement mechanisms
- Documentation and substantiation requirements

**Fallback Surrogacy Model:**
- If no split possible, Party continues operating the Shared Contract for benefit of the other
- Cash, receivables, and obligations flow through accordingly
- Clear accounting and reporting requirements
- Risk allocation and indemnification framework

**Contract Management:**
- Contract ends at term expiry; no automatic renewal
- Clear termination and renewal procedures
- Transition planning and coordination
- Integration with overall contract management

**Exclusions and Limitations:**
- Shared Contracts under TSA excluded
- Already transferred contracts excluded
- Contracts governed by Step Plan excluded
- Clear scope and application limitations

Generate comprehensive shared contract framework that establishes precise mechanisms for contract separation and management.
"""

    def get_article_9_clause_9_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.7 - Back-To-Back Arrangements"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in back-to-back arrangements and interim operating structures in complex carve-out transactions. You have extensive experience in drafting sophisticated provisions for handling contracts that cannot be transferred by closing.

**INSTRUCTION:**
Draft Clause 9.7 - BACK-TO-BACK ARRANGEMENTS for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for back-to-back arrangements, including interim operation, indemnification, enforcement rights, and contract expiry handling.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Interim Framework: Multi-jurisdictional back-to-back and interim operating structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Trigger Conditions**: Establish when back-to-back arrangements apply
2. **Interim Operation**: Define Buyer acting on behalf of Seller with indemnification
3. **Enforcement Rights**: Address Buyer's right to instruct Seller actions
4. **Contract Expiry**: Handle contract expiry and termination procedures
5. **Post-Termination**: Address post-termination rights and obligations
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Trigger and Application:**
- Applies if an Included Contract isn't transferred by Closing
- Clear trigger conditions and application scope
- Integration with overall transfer framework
- Notification and documentation requirements

**Interim Operation Structure:**
- Buyer (Local Transferee) acts on behalf of Seller (Local Transferor)
- Buyer indemnifies Seller (except Seller's own breaches)
- Seller transfers proceeds to Buyer
- Clear agency and authority framework

**Enforcement and Control:**
- Buyer may instruct Seller to act on contract (at Buyer's cost)
- Clear instruction and communication protocols
- Authority limits and decision-making framework
- Cost allocation and reimbursement mechanisms

**Contract Expiry Management:**
- If not transferred before expiry, Seller lets it lapse or terminates on Buyer's request
- Clear expiry notification and decision procedures
- Transition planning and coordination
- Risk mitigation and contingency planning

**Post-Termination Rights:**
- Seller may unilaterally terminate expired contract (with notice)
- Clear termination procedures and documentation
- Final settlement and accounting requirements
- Integration with overall contract management

**Risk Allocation:**
- Clear indemnification framework
- Exception for Seller's own breaches
- Risk mitigation and insurance considerations
- Integration with overall risk allocation

Generate comprehensive back-to-back framework that establishes precise mechanisms for interim contract operation.
"""

    def get_article_9_clause_9_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.8 - Transfer of the Employees"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in employee transfer mechanisms and employment law compliance in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for employee transfers across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 9.8 - TRANSFER OF THE EMPLOYEES for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for employee transfers, including transfer mechanisms, effort obligations, consultations, and indemnification.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Employment Framework: Multi-jurisdictional employee transfer and compliance requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Transfer Mechanism**: Establish Seller obligation to ensure transfer per Applicable Law
2. **Effort Obligations**: Define both Parties' support for transfer process
3. **Objecting Employees**: Address employees who object to transfer
4. **Consultations**: Establish required consultation procedures per local laws
5. **Seller Obligations**: Define consultation conduct and indemnification
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Transfer Framework:**
- Seller ensures transfer per Applicable Law and Carve-Out Step Plan
- Clear transfer procedures and documentation
- Integration with overall transaction framework
- Compliance with employment law requirements

**Effort and Support:**
- Both Parties support transfer process
- Objecting Employees remain with Seller
- Clear effort obligations and coordination
- Resource allocation and support mechanisms

**Mexican Employee Treatment:**
- Prefer employer substitution where possible
- Else Buyer may offer employment
- Seller gives data and pays termination if refused
- Clear procedures and documentation

**Consultation Requirements:**
- Required consultation per local laws before transfer
- Seller conducts consultations
- Seller informs Buyer and provides evidence
- Clear consultation procedures and documentation

**Seller Indemnification:**
- Seller indemnifies Buyer for Objecting or Non-Employees
- Seller indemnifies Buyer for Seller's law violations
- Clear indemnification framework and procedures
- Integration with overall indemnification structure

**Pension and Benefits:**
- Pension rights handled per Carve-Out Step Plan
- Integration with overall benefits framework
- Clear transition and coordination procedures
- Compliance with pension and benefits law

Generate comprehensive employee transfer framework that establishes precise mechanisms for employment transition.
"""

    def get_article_9_clause_9_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.9 - Intellectual Property Rights"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in intellectual property transfer mechanisms and IP law compliance in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for IP transfers across multiple jurisdictions.

**INSTRUCTION:**
Draft Clause 9.9 - INTELLECTUAL PROPERTY RIGHTS for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for IP transfers, including transfer obligations, clarification of scope, and integration with ancillary agreements.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- IP Framework: Multi-jurisdictional IP transfer and protection requirements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Transfer Obligation**: Establish Seller/Local Transferor obligation to transfer Included IPR
2. **Actions Required**: Define signing, filings, and other actions required
3. **Scope Clarification**: Address no implied license or transfer unless explicitly stated
4. **Integration**: Ensure integration with Agreement and Ancillary Agreements
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Transfer Framework:**
- Seller/Local Transferor to take actions (signing, filings) to transfer Included IPR
- Clear transfer procedures and documentation
- Integration with Agreement and Ancillary Agreements
- Compliance with IP law requirements

**Required Actions:**
- Signing of transfer documents and agreements
- Filing of transfer applications and registrations
- Recordation of transfers in relevant registries
- Clear action requirements and timelines

**Scope and Limitations:**
- No implied license or transfer of any Seller IP unless explicitly stated
- Clear scope definition and limitations
- Integration with overall IP framework
- Protection of Seller's retained IP rights

**Integration and Coordination:**
- Integration with Agreement and Ancillary Agreements
- Coordination with overall transaction framework
- Cross-reference to relevant IP provisions
- Consistency with other transfer mechanisms

Generate comprehensive IP transfer framework that establishes precise mechanisms for intellectual property transition.
"""

    def get_article_9_clause_9_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.10 - Insurance"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in insurance transition mechanisms and risk management in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for insurance coverage transitions and claims handling.

**INSTRUCTION:**
Draft Clause 9.10 - INSURANCE for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for insurance transition, including policy transfers, claims handling, and coverage coordination.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Insurance Framework: Multi-jurisdictional insurance transition and claims management

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Insurance Transition**: Address no Seller group policies transfer except standalone ones
2. **Buyer Insurance**: Establish Buyer obligation to procure its own insurance
3. **Pre-Closing Claims**: Address Seller pursuit of claim recovery and proceeds remittance
4. **Occurrence Coverage**: Handle claims for pre-Closing incidents
5. **Buyer Role**: Define Buyer notification and assistance obligations
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Insurance Transition Framework:**
- No Seller group policies transfer (except standalone ones)
- Buyer must procure its own insurance
- Seller to assist in insurance procurement
- Clear transition procedures and coordination

**Claims Management:**
- Seller pursues claim recovery and remits net proceeds to Buyer
- Clear claims procedures and documentation
- Integration with overall claims framework
- Coordination between Parties

**Occurrence Coverage:**
- Seller helps with claims for pre-Closing incidents
- Buyer covers deductible
- Clear coverage coordination and procedures
- Risk allocation and cost sharing

**Buyer Obligations:**
- Buyer notifies Seller and helps with claims
- Buyer prepays litigation costs and deductibles
- Clear notification and assistance procedures
- Cost allocation and reimbursement mechanisms

**Integration and Coordination:**
- Integration with overall insurance framework
- Coordination with risk management strategy
- Cross-reference to relevant insurance provisions
- Consistency with other transition mechanisms

Generate comprehensive insurance framework that establishes precise mechanisms for insurance transition and claims management.
"""

    def get_article_9_clause_9_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.11 - ERP Separation"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in IT system separation and technology transition in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for ERP and IT system separations.

**INSTRUCTION:**
Draft Clause 9.11 - ERP SEPARATION for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for ERP separation, including transitional arrangements, data security, and mutual cooperation.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- IT Framework: Multi-jurisdictional ERP separation and system transition

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **If Not Completed**: Address ERP Separation under TSA if not completed by Closing
2. **Transitional Access**: Establish Seller provision of transitional ERP access
3. **Mutual Cooperation**: Define cooperation between Remaining Group and {getattr(analysis, 'seller_group_entities', '[SELLER_GROUP_ENTITIES]')}
4. **Data Security**: Address shared access controls and authentication protocols
5. **Cost Allocation**: Establish Seller responsibility for costs
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Separation Framework:**
- If not completed by Closing, ERP Separation occurs under TSA
- Seller provides transitional ERP access
- Mutual cooperation between Remaining Group and {getattr(analysis, 'seller_group_entities', '[SELLER_GROUP_ENTITIES]')}
- Clear separation procedures and timelines

**Transitional Arrangements:**
- Seller provides transitional ERP access
- Clear access protocols and procedures
- Integration with TSA framework
- Coordination and communication requirements

**Data Security and Controls:**
- Shared access controls and authentication protocols
- Data protection and privacy compliance
- Security protocols and procedures
- Integration with overall security framework

**Cost Allocation:**
- Costs borne by Seller
- Clear cost allocation and reimbursement mechanisms
- Documentation and substantiation requirements
- Integration with overall cost framework

**Protocol Agreement:**
- Protocol to be agreed separately
- Clear agreement procedures and documentation
- Integration with overall framework
- Coordination with other agreements

Generate comprehensive ERP separation framework that establishes precise mechanisms for IT system transition.
"""

    def get_article_9_clause_9_12_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.12 - Indemnification"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in indemnification frameworks and risk allocation in complex carve-out transactions. You have extensive experience in drafting comprehensive indemnification provisions that ensure proper risk allocation between parties.

**INSTRUCTION:**
Draft Clause 9.12 - INDEMNIFICATION for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive indemnification framework, including buyer and seller indemnities, coverage scope, and "without duplication" principles.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Indemnification Framework: Multi-jurisdictional risk allocation and protection

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Buyer Indemnity**: Establish Buyer indemnification for Included Liabilities
2. **Seller Indemnity**: Establish Seller indemnification for Excluded Liabilities
3. **Coverage Scope**: Define direct/indirect foreseeable Losses and all Losses
4. **Without Duplication**: Apply "without duplication" principles
5. **Integration**: Ensure integration with overall indemnification framework
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Buyer Indemnification:**
- Buyer indemnifies Seller for Included Liabilities
- Covers direct/indirect foreseeable Losses (judgments, legal, fines, taxes, environmental)
- Applies "without duplication" principle
- Clear indemnification procedures and documentation

**Seller Indemnification:**
- Seller indemnifies Buyer for Excluded Liabilities
- Covers all Losses
- Also applies "without duplication" principle
- Clear indemnification procedures and documentation

**Coverage and Scope:**
- Direct and indirect foreseeable Losses
- Judgments, legal costs, fines, taxes, environmental
- All Losses for Seller indemnification
- Clear scope definition and limitations

**Integration and Coordination:**
- Integration with overall indemnification framework
- Cross-reference to relevant indemnification provisions
- Consistency with other risk allocation mechanisms
- Coordination with insurance and other protections

Generate comprehensive indemnification framework that establishes precise risk allocation mechanisms.
"""

    def get_article_9_clause_9_13_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.13 - CELdek Pricing"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in pricing mechanisms and intercompany arrangements in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for pricing finalization and intercompany arrangements.

**INSTRUCTION:**
Draft Clause 9.13 - CELDEK PRICING for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for pricing finalization, including forward supply, reverse supply, and margin application.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Pricing Framework: Multi-jurisdictional pricing finalization and intercompany arrangements

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Pricing Finalization**: Establish Parties obligation to finalize pricing arrangements
2. **Forward Supply**: Address {getattr(analysis, 'forward_supply_schedule', '[FORWARD_SUPPLY_SCHEDULE]')} (forward supply) pricing
3. **Reverse Supply**: Address {getattr(analysis, 'reverse_supply_schedule', '[REVERSE_SUPPLY_SCHEDULE]')} (EMEA/China reverse supply) pricing
4. **Margin Application**: Use margin in Carve-Out Financials until final pricing
5. **Integration**: Ensure integration with Carve-Out Step Plan
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Pricing Finalization Framework:**
- Parties to finalize pricing arrangements
- Clear finalization procedures and timelines
- Integration with overall pricing framework
- Coordination and communication requirements

**Forward Supply Pricing:**
- {getattr(analysis, 'forward_supply_schedule', '[FORWARD_SUPPLY_SCHEDULE]')} (forward supply) pricing finalization
- Clear pricing mechanisms and procedures
- Integration with supply arrangements
- Documentation and substantiation requirements

**Reverse Supply Pricing:**
- {getattr(analysis, 'reverse_supply_schedule', '[REVERSE_SUPPLY_SCHEDULE]')} (EMEA/China reverse supply) pricing finalization
- Clear pricing mechanisms and procedures
- Integration with reverse supply arrangements
- Documentation and substantiation requirements

**Margin Application:**
- Use margin in Carve-Out Financials until final pricing
- Applies to intercompany pricing
- Clear margin application procedures
- Integration with financial framework

**Step Plan Integration:**
- Refer to {getattr(analysis, 'step_plan_reference', '[STEP_PLAN_REFERENCE]')} of Carve-Out Step Plan
- Integration with overall step plan framework
- Coordination with other step plan items
- Consistency with overall transaction structure

Generate comprehensive pricing framework that establishes precise mechanisms for pricing finalization and intercompany arrangements.
"""

    def get_article_9_clause_9_14_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.14 - Guarantees of {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')}"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are a senior M&A counsel specializing in guarantee arrangements and liability transfer mechanisms in complex carve-out transactions. You have extensive experience in drafting comprehensive provisions for handling legacy guarantees and liability transfers.

**INSTRUCTION:**
Draft Clause 9.14 - GUARANTEES OF {getattr(analysis, 'target_entities', '[TARGET_ENTITIES]')} for Article 9 of the Sales Purchase Agreement. This clause must establish comprehensive framework for handling legacy guarantees, including discovery, transfer efforts, backstop arrangements, and indemnification.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with guarantor requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific regulatory considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international enforcement implications
- Guarantee Framework: Multi-jurisdictional guarantee discovery and transfer mechanisms

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Discovery Process**: Establish notification procedures for legacy Relevant Guarantees
2. **Transfer Efforts**: Define Seller best efforts to transfer liability to Remaining {getattr(analysis, 'buyer_group_entities', '[BUYER_GROUP_ENTITIES]')}
3. **Buyer Cooperation**: Address Buyer cooperation in transfer process
4. **Backstop Arrangements**: Establish Seller backstop until replacement
5. **Indemnification**: Define Seller indemnification for consequences
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Discovery and Notification:**
- If any Party finds a legacy Relevant Guarantee post-Closing
- Notify the other Party
- Clear notification procedures and documentation
- Integration with overall discovery framework

**Transfer Efforts:**
- Seller uses best efforts to transfer liability to Remaining {getattr(analysis, 'buyer_group_entities', '[BUYER_GROUP_ENTITIES]')}
- Clear effort standards and procedures
- Documentation and substantiation requirements
- Integration with overall transfer framework

**Buyer Cooperation:**
- Buyer cooperates in transfer process
- Clear cooperation obligations and procedures
- Coordination and communication requirements
- Integration with overall cooperation framework

**Backstop Arrangements:**
- Seller must backstop any Relevant Guarantee until replaced
- Clear backstop procedures and documentation
- Risk allocation and protection mechanisms
- Integration with overall risk framework

**Indemnification Framework:**
- Seller indemnifies Buyer for consequences
- Applies even if disclosed or known
- Clear indemnification procedures and documentation
- Integration with overall indemnification framework

Generate comprehensive guarantee framework that establishes precise mechanisms for legacy guarantee handling and transfer.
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