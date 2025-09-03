"""
Article 15 - Miscellaneous Prompts
Ultra-detailed prompts for SPA miscellaneous clauses with chain prompting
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

class Article15Miscellaneous:
    def get_article_15_clause_15_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.1 - Confidentiality and No Announcements"""
        
        # Extract confidentiality and announcement data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        confidentiality_period = structured_fields.get("confidentiality_period", "")
        announcement_restrictions = structured_fields.get("announcement_restrictions", "")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are senior M&A counsel drafting Section 15.1 ("Confidentiality and No Announcements") of an SPA. You have extensive experience in drafting comprehensive confidentiality provisions that establish clear information protection and announcement controls.

**INSTRUCTION:**
Draft Clause 15.1 - CONFIDENTIALITY AND NO ANNOUNCEMENTS for Article 15 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Confidentiality Period: {confidentiality_period if confidentiality_period else "Standard confidentiality period"}
- Announcement Restrictions: {announcement_restrictions if announcement_restrictions else "Mutual consent required for announcements"}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Apply confidentiality obligations to both "{seller_name}" and "{buyer_name}"
2. Protect information related to "{target_company}" acquisition
3. Include specific confidentiality period "{confidentiality_period}" if provided
4. Apply announcement restrictions "{announcement_restrictions}"
5. Use "{governing_law}" for confidentiality enforcement

**CONFIDENTIALITY FRAMEWORK WITH EXTRACTED DATA:**
- Parties: {seller_name} and {buyer_name} mutual confidentiality obligations
- Transaction Reference: Confidentiality regarding {target_company} acquisition
- Information Scope: All transaction-related confidential information
- Duration: {confidentiality_period if confidentiality_period else "Standard confidentiality period"}
- Legal Framework: Enforced under {governing_law}

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all miscellaneous and administrative aspects
8. Include specific confidentiality and governance frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **MISCELLANEOUS FRAMEWORKS**: Use established miscellaneous and administrative patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **CONFIDENTIALITY STRUCTURES**: Use proven confidentiality and disclosure frameworks from clause library
- **GOVERNANCE PATTERNS**: Apply governance and administrative mechanism patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Confidentiality Obligations**: Establish strict confidentiality for Buyer's info, Seller's info, and transaction existence/terms
2. **Business Information**: Address confidentiality until and post-Closing
3. **Carved-out Exceptions**: Enumerate specific exceptions to confidentiality
4. **Disclosure Notice**: Establish notification obligations before permitted disclosures
5. **Public Announcements**: Address press release and public disclosure controls
6. **Confidentiality Release**: Address automatic release at Closing
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Confidentiality Obligations (15.1.1):**
- Each Party (and their Affiliates/Representatives) must keep strictly confidential:
  - (a) Buyer's info (Seller-side obligation)
  - (b) Seller's info (Buyer-side obligation)
  - (c) Existence and terms of the transaction (mutual obligation)
- Buyer must keep Business info confidential until Closing
- Seller must keep Business info confidential post-Closing
- Clear obligation scope and timing

**Carved-out Exceptions (15.1.2):**
- Enumerate exceptions to confidentiality:
  - (a) Required legal, regulatory, and exchange disclosures (minimum required disclosure only)
  - (b) Disclosures for legal/arbitral disputes
  - (c) Disclosures to Tax Authorities
  - (d) Disclosures to professional advisors, funders
  - (e) Disclosures to {getattr(analysis, 'investor_entities', '[INVESTOR_ENTITIES]')}, its affiliates, or investors, as needed
  - (f) Public domain information (not due to breach)
  - (g) Consented disclosures
  - (h) Disclosures to AIP, LLC, its affiliates, or investors, as needed
- Clear exception scope and application

**Disclosure Notice (15.1.3):**
- Before permitted disclosures, Party must, if legally/practically possible, notify other Party with opportunity to contest or manage disclosure timing/content
- Clear notification requirements and procedures

**Public Announcements (15.1.4):**
- No press release/public disclosure re: Transaction Documents without written consent of other Party
- Consent cannot be unreasonably withheld or delayed
- Consent must cover timing, form, and content
- Except where disclosures fall under exceptions listed above
- Clear announcement controls and consent requirements

**Confidentiality Release (15.1.5):**
- At Closing, Seller automatically releases Buyer from earlier confidentiality obligations, except with respect to Seller's or Affiliates' "Confidential Information"
- Clear release scope and timing
- Integration with overall confidentiality framework

Generate comprehensive confidentiality framework that establishes precise information protection and announcement control mechanisms.
"""

    def get_article_15_clause_15_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.2 - Notices"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A contract counsel drafting Section 15.2 ("Notices") for an SPA. You have extensive experience in drafting comprehensive notice provisions that establish clear communication requirements and timing mechanisms.

**INSTRUCTION:**
Draft Clause 15.2 - NOTICES for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive notice framework, including communication requirements, timing mechanisms, and cost allocation.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex notice requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific communication considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international notice implications
- Notice Framework: Multi-jurisdictional communication and timing mechanisms

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Communication Requirements**: All written notices/communications must be in English and sent to notified address
2. **Alternate Instructions**: Follow any alternate instructions set forth in the SPA
3. **Timing of Receipt**: Establish deemed receipt timing for hand/courier and email
4. **Actual Receipt**: Earlier actual receipt overrides deemed timings
5. **Cost Allocation**: Each Party bears its own fees and expenses
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Communication Requirements:**
- All written notices/communications must:
  - Be in English
  - Be sent to the notified address of the receiving Party per this clause
  - Follow any alternate instructions set forth in the SPA
- Clear communication standards and procedures

**Timing of Receipt (15.2.1):**
- (a) Hand/Courier (with delivery receipt): deemed received
  - Same day before {getattr(analysis, 'notice_cutoff_time', '[NOTICE_CUTOFF_TIME]')} if business day
  - Otherwise, at {getattr(analysis, 'notice_next_day_time', '[NOTICE_NEXT_DAY_TIME]')} next business day
- (b) Email: deemed received
  - Same day before {getattr(analysis, 'notice_cutoff_time', '[NOTICE_CUTOFF_TIME]')} if business day and no delivery failure
  - Otherwise, at {getattr(analysis, 'notice_next_day_time', '[NOTICE_NEXT_DAY_TIME]')} next business day
- Earlier actual receipt overrides deemed timings
- Clear timing mechanisms and overrides

**Cost Allocation (15.2.2):**
- Each Party bears its own fees and expenses (including legal) for SPA negotiation, preparation, execution—unless otherwise stated
- Clear cost allocation and exceptions

Generate comprehensive notice framework that establishes precise communication requirements and timing mechanisms.
"""

    def get_article_15_clause_15_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.3 - Variations"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A counsel drafting Section 15.3 ("Variations") of a Share Purchase Agreement. You have extensive experience in drafting comprehensive variation provisions that establish clear amendment requirements and formalities.

**INSTRUCTION:**
Draft Clause 15.3 - VARIATIONS for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive variation framework, including amendment requirements and formalities.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex variation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific amendment considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international variation implications
- Variation Framework: Multi-jurisdictional amendment requirements and formalities

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Amendment Requirements**: All amendments/changes/modifications must be in writing
2. **Agreement Reference**: Specifically refer to this Agreement
3. **Signature Requirements**: Be signed by (or on behalf of) the Party to be bound
4. **Validity**: No oral, implied, or unsigned variation is valid
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Amendment Framework:**
- All amendments/changes/modifications must:
  - (a) Be in writing
  - (b) Specifically refer to this Agreement
  - (c) Be signed by (or on behalf of) the Party to be bound
- No oral, implied, or unsigned variation is valid
- Clear amendment requirements and formalities
- Integration with overall agreement framework

Generate comprehensive variation framework that establishes precise amendment requirements and formalities.
"""

    def get_article_15_clause_15_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.4 - Waiver"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A contract lawyer drafting Section 15.4 ("Waiver") of an SPA. You have extensive experience in drafting comprehensive waiver provisions that establish clear waiver requirements and enforcement mechanisms.

**INSTRUCTION:**
Draft Clause 15.4 - WAIVER for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive waiver framework, including waiver requirements and enforcement limitations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex waiver requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific enforcement considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international waiver implications
- Waiver Framework: Multi-jurisdictional waiver requirements and enforcement

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Waiver Requirements**: Any waiver of any right must be made in writing
2. **Application Scope**: Applies only to the Party to whom it's addressed and the specific matter for which it's granted
3. **Failure/Delay**: Failure or delay in exercising any right/remedy does not constitute waiver
4. **Future Enforcement**: No limitation on future enforcement
5. **Time Bar Exception**: Exception where the right/remedy has an express time bar
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Waiver Requirements (15.4.1):**
- Any waiver of any right must be made in writing
- Applies only to the Party to whom it's addressed and the specific matter for which it's granted
- Clear waiver requirements and scope

**Enforcement Limitations (15.4.2):**
- Failure or delay in exercising any right/remedy does not constitute waiver
- No limitation on future enforcement
- Exception: where the right/remedy has an express time bar
- Clear enforcement limitations and exceptions

Generate comprehensive waiver framework that establishes precise waiver requirements and enforcement mechanisms.
"""

    def get_article_15_clause_15_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.5 - Effect of Termination"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are drafting Section 15.5 ("Effect of termination") for an SPA. You have extensive experience in drafting comprehensive termination provisions that establish clear termination effects and survival mechanisms.

**INSTRUCTION:**
Draft Clause 15.5 - EFFECT OF TERMINATION for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive termination framework, including termination effects and survival provisions.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex termination requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific termination considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international termination implications
- Termination Framework: Multi-jurisdictional termination effects and survival

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Application Scope**: Applies where Agreement is terminated under Clauses 4.5 and 5.7
2. **Termination Effect**: Upon termination, no further obligations between the Parties under the Agreement
3. **Breach Exception**: Breaches committed prior to termination remain enforceable
4. **Surviving Provisions**: Surviving Provisions expressly stated to survive termination remain effective
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Termination Framework:**
- Applies where Agreement is terminated under Clauses 4.5 and 5.7
- Upon termination:
  - No further obligations between the Parties under the Agreement
- Exceptions:
  - (a) Breaches committed prior to termination remain enforceable
  - (b) Surviving Provisions expressly stated to survive termination remain effective
- Reference Clauses 4.5 and 5.7 explicitly
- Clear termination effects and survival mechanisms

Generate comprehensive termination framework that establishes precise termination effects and survival mechanisms.
"""

    def get_article_15_clause_15_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.6 - Assignments"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are drafting Section 15.6 ("Assignments") of an SPA. You have extensive experience in drafting comprehensive assignment provisions that establish clear transfer restrictions and consent requirements.

**INSTRUCTION:**
Draft Clause 15.6 - ASSIGNMENTS for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive assignment framework, including transfer restrictions and consent requirements.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex assignment requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific transfer considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international assignment implications
- Assignment Framework: Multi-jurisdictional transfer restrictions and consent

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Transfer Prohibition**: No Party may assign, transfer, pledge, or create security interest without prior written consent
2. **Scope Coverage**: Applies to all forms of legal assignment, merger, pledge, or security interest
3. **Consent Requirements**: Consent must be express, written, and obtained in advance
4. **No Implied Exceptions**: No implied exceptions permitted
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Assignment Framework:**
- No Party may:
  - Assign
  - Transfer (by merger, law, or otherwise)
  - Pledge
  - Create any other security interest
  —in any rights/obligations under the Agreement without prior written consent of the other Party
- Applies to all forms of legal assignment, merger, pledge, or security interest
- No implied exceptions permitted; consent must be express, written, and obtained in advance
- Clear transfer restrictions and consent requirements

Generate comprehensive assignment framework that establishes precise transfer restrictions and consent mechanisms.
"""

    def get_article_15_clause_15_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.7 - Costs"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A counsel drafting Section 15.7 ("Costs") of an SPA. You have extensive experience in drafting comprehensive cost allocation provisions that establish clear responsibility frameworks.

**INSTRUCTION:**
Draft Clause 15.7 - COSTS for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive cost framework, including cost allocation and responsibility mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex cost requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific cost considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international cost implications
- Cost Framework: Multi-jurisdictional cost allocation and responsibility

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Cost Responsibility**: Each Party is responsible for its own fees and expenses
2. **Legal Costs**: Including legal costs
3. **Scope Coverage**: Applies to costs incurred in negotiation, preparation, and execution
4. **Exception**: "unless otherwise stated" in the Agreement
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Cost Framework:**
- Each Party is responsible for its own:
  - Fees and expenses
  - Including legal costs
- Applies to costs incurred in:
  - Negotiation, preparation, and execution of:
    - the Carve-Out Transactions
    - the Transactions
    - any ancillary matters
- Exception: "unless otherwise stated" in the Agreement
- Clear cost allocation and responsibility mechanisms

Generate comprehensive cost framework that establishes precise cost allocation and responsibility mechanisms.
"""

    def get_article_15_clause_15_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.8 - Sales of Goods Act and CISG"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A counsel drafting Section 15.8 ("Sales of Goods Act and CISG") of an SPA. You have extensive experience in drafting comprehensive legal exclusion provisions that establish clear law application boundaries.

**INSTRUCTION:**
Draft Clause 15.8 - SALES OF GOODS ACT AND CISG for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive legal exclusion framework, including specific law exclusions.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex legal requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific law considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international law implications
- Legal Framework: Multi-jurisdictional law exclusions and application

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Law Exclusions**: Exclude the application of specific laws
2. **Scope Coverage**: Apply to this Agreement or any of the Transactions
3. **Specific Laws**: Address Swedish Sale of Goods Act, CISG, and implementing laws
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Legal Exclusion Framework:**
- Exclude the application of:
  - (i) {getattr(analysis, 'excluded_law_1', '[EXCLUDED_LAW_1]')}
  - (ii) {getattr(analysis, 'excluded_law_2', '[EXCLUDED_LAW_2]')}
  - (iii) {getattr(analysis, 'excluded_law_3', '[EXCLUDED_LAW_3]')}
  — in relation to this Agreement or any of the Transactions
- Clear law exclusions and application scope

Generate comprehensive legal exclusion framework that establishes precise law application boundaries.
"""

    def get_article_15_clause_15_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.9 - Severability"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are M&A counsel drafting Section 15.9 ("Severability") for an SPA. You have extensive experience in drafting comprehensive severability provisions that establish clear invalidity handling mechanisms.

**INSTRUCTION:**
Draft Clause 15.9 - SEVERABILITY for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive severability framework, including invalidity handling and amendment mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex severability requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific validity considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international severability implications
- Severability Framework: Multi-jurisdictional invalidity handling and amendment

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Invalidity Effect**: If any provision is invalid, does not affect validity of remaining provisions
2. **Agreement Validity**: Does not affect the Agreement as a whole
3. **Material Impairment**: If invalidity materially impairs benefit/performance, defective provision(s) shall be reasonably amended
4. **Commercial Balance**: Amendment to restore commercial balance
5. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Severability Framework:**
- If any provision of the Agreement is invalid (in whole or part):
  - Does not affect validity of remaining provisions or the Agreement as a whole
- If invalidity materially impairs benefit/performance of a Party:
  - The defective provision(s) shall be reasonably amended to restore commercial balance
- Clear invalidity handling and amendment mechanisms

Generate comprehensive severability framework that establishes precise invalidity handling and amendment mechanisms.
"""

    def get_article_15_clause_15_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.10 - Governing Law"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A lawyer drafting Section 15.10 ("Governing Law") for an SPA. You have extensive experience in drafting comprehensive governing law provisions that establish clear law application and conflict exclusion mechanisms.

**INSTRUCTION:**
Draft Clause 15.10 - GOVERNING LAW for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive governing law framework, including law application and conflict exclusions.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex governing law requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific law considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international law implications
- Law Framework: Multi-jurisdictional governing law and conflict exclusions

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Governing Law**: The Agreement is governed by and construed under the laws of {getattr(analysis, 'governing_law', '[GOVERNING_LAW]')}
2. **Conflict Exclusion**: Exclude all reference to:
  - {getattr(analysis, 'governing_law_conflict_principles', '[GOVERNING_LAW_CONFLICT_PRINCIPLES]')}
  - {getattr(analysis, 'other_state_conflict_rules', '[OTHER_STATE_CONFLICT_RULES]')}
3. **Application Disallowance**: Application of foreign law via conflict rules is disallowed
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Governing Law Framework:**
- The Agreement is governed by and construed under the laws of {getattr(analysis, 'governing_law', '[GOVERNING_LAW]')}
- Exclude all reference to:
  - {getattr(analysis, 'governing_law_conflict_principles', '[GOVERNING_LAW_CONFLICT_PRINCIPLES]')}
  - {getattr(analysis, 'other_state_conflict_rules', '[OTHER_STATE_CONFLICT_RULES]')}
  (i.e., application of foreign law via conflict rules is disallowed)
- Clear law application and conflict exclusions

Generate comprehensive governing law framework that establishes precise law application and conflict exclusion mechanisms.
"""

    def get_article_15_clause_15_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.11 - Disputes"""
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are drafting Section 15.11 ("Disputes") for an SPA. You have extensive experience in drafting comprehensive dispute resolution provisions that establish clear arbitration mechanisms and confidentiality requirements.

**INSTRUCTION:**
Draft Clause 15.11 - DISPUTES for Article 15 of the Sales Purchase Agreement. This clause must establish comprehensive dispute framework, including arbitration procedures, confidentiality, and assignment binding.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex dispute requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific dispute considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international dispute implications
- Dispute Framework: Multi-jurisdictional arbitration and confidentiality mechanisms

VALIDATED TRANSACTIONAL DATA:
{self._format_structured_fields_advanced(structured_fields)}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Arbitration Requirement**: Any dispute must be finally settled by arbitration under SCC Arbitration Institute Rules
2. **Arbitration Details**: Seat = {getattr(analysis, 'arbitration_seat', '[ARBITRATION_SEAT]')}, Tribunal = {getattr(analysis, 'arbitration_tribunal_size', '[ARBITRATION_TRIBUNAL_SIZE]')} arbitrators, Language = {getattr(analysis, 'arbitration_language', '[ARBITRATION_LANGUAGE]')}
3. **Confidentiality**: Subject to 15.1.2, Parties must ensure proceedings are strictly confidential
4. **Confidentiality Scope**: Covers existence, information, awards/decisions
5. **Exception**: Disclosure to arbitrators/legal counsel for protection of legal rights
6. **Assignment Binding**: If Agreement is assigned/transferred, assignee/transferee is automatically bound by arbitration clause
7. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Arbitration Framework (15.11.1):**
- Any dispute, controversy, or claim (including validity, breach, or termination of Agreement/Transaction Documents)
- Must be finally settled by arbitration under SCC Arbitration Institute Rules
- Seat = {getattr(analysis, 'arbitration_seat', '[ARBITRATION_SEAT]')}
- Tribunal = {getattr(analysis, 'arbitration_tribunal_size', '[ARBITRATION_TRIBUNAL_SIZE]')} arbitrators
- Language = {getattr(analysis, 'arbitration_language', '[ARBITRATION_LANGUAGE]')}
- Clear arbitration requirements and procedures

**Confidentiality (15.11.2):**
- Subject to 15.1.2, Parties must ensure proceedings are strictly confidential
- Covers:
  - existence of proceedings
  - information disclosed
  - awards/decisions
- Exception: disclosure to arbitrators/legal counsel for protection of legal rights
- Clear confidentiality requirements and exceptions

**Assignment Binding (15.11.3):**
- If Agreement is assigned/transferred, assignee/transferee is automatically bound by arbitration clause
- Clear assignment binding mechanism
- Integration with overall assignment framework

Generate comprehensive dispute framework that establishes precise arbitration procedures and confidentiality mechanisms.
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