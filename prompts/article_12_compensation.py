"""
Article 12 - Compensation, Remedies, and Limitations Prompts
Ultra-detailed prompts for SPA compensation, remedies, and limitations clauses with chain prompting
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

class Article12Compensation:
    def get_article_12_clause_12_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.1 - Compensation, Remedies and Limitations"""
        
        # Extract compensation and remedy data
        seller_name = structured_fields.get("seller_name", "[SELLER]")
        buyer_name = structured_fields.get("buyer_name", "[BUYER]")
        target_company = structured_fields.get("target_company_name", "[TARGET_COMPANY]")
        purchase_price = structured_fields.get("purchase_price", "[PURCHASE_PRICE]")
        liability_caps = structured_fields.get("liability_caps", "")
        governing_law = structured_fields.get("governing_law", "[JURISDICTION]")
        transaction_type = structured_fields.get("transaction_type", "Share Purchase Agreement")
        
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.1 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive compensation and remedy frameworks that establish clear liability structures and claim management.

**INSTRUCTION:**
Draft Clause 12.1 - COMPENSATION, REMEDIES AND LIMITATIONS for Article 12 of the Share Purchase Agreement using actual extracted transaction data.

**EXTRACTED TRANSACTION DATA (USE THESE ACTUAL VALUES):**
- Seller: {seller_name}
- Buyer: {buyer_name}
- Target Company: {target_company}
- Purchase Price: {purchase_price}
- Liability Caps: {liability_caps if liability_caps else "Purchase price liability cap"}
- Governing Law: {governing_law}
- Transaction Type: {transaction_type}

**DATA INTEGRATION REQUIREMENTS:**
1. Reference specific parties "{seller_name}" and "{buyer_name}" in compensation obligations
2. Apply to acquisition of "{target_company}"
3. Use actual purchase price "{purchase_price}" for liability calculations
4. Include liability caps "{liability_caps}" if specified
5. Apply "{governing_law}" to compensation procedures

**COMPENSATION FRAMEWORK WITH EXTRACTED DATA:**
- Obligor: {seller_name} compensation and indemnity obligations
- Beneficiary: {buyer_name} as acquiring party
- Transaction Reference: Acquisition of {target_company}
- Liability Base: Related to {purchase_price} transaction value
- Legal Framework: Governed by {governing_law}

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**CRITICAL REQUIREMENTS:**
1. Generate ACTUAL CLAUSE CONTENT - not just guidance
2. Each clause should be comprehensive with proper legal language (300-600 words per clause)
3. Use the extracted transaction data to customize clauses
4. **MANDATORY**: Use the clause library extensively for generating all clauses and definitions
5. Reference the clause library for high-quality clause structures and proven legal language
6. Include all necessary subclauses and conditions with full detail
7. Provide comprehensive coverage of all compensation and indemnity aspects
8. Include specific limitation and remedy frameworks
9. **CLAUSE LIBRARY DEPENDENCY**: Generate clauses based on clause library variations from many SPAs

**MANDATORY CLAUSE LIBRARY USAGE:**
- **PRIMARY SOURCE**: Use clause library as the primary source for all clause generation
- **PROVEN VARIATIONS**: Leverage clause library's variations from multiple SPAs for comprehensive coverage
- **COMPENSATION FRAMEWORKS**: Use established compensation and indemnity patterns from clause library
- **LEGAL LANGUAGE**: Adopt sophisticated legal language patterns from clause library examples
- **LIMITATION STRUCTURES**: Use proven limitation and remedy frameworks from clause library
- **INDEMNITY PATTERNS**: Apply indemnity and compensation mechanism patterns from clause library
- **COMPREHENSIVE ADAPTATION**: Adapt clause library examples to actual transaction data

**RULES:**
1. **Clause Limitations**: State that clause limitations in Section 12 do not apply to claims under Clause 9.14.3, except specific clauses
2. **Compensation Framework**: Establish Seller compensation for all Losses from breach of Agreement
3. **Carve-Out Claims**: Address claims concerning Carve-Out Transactions under SPA only
4. **Exception Structure**: Define precise exceptions to clause limitations
5. **Integration**: Ensure integration with overall compensation framework
6. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage

MANDATORY ELEMENTS TO COVER:
**Clause Limitations Framework:**
- Clause limitations in Section 12 do not apply to claims under Clause 9.14.3
- Except Clauses 12.4.5, 12.5.1(e), 12.6.4, and 12.7
- Clear exception structure and application scope
- Integration with overall limitation framework

**Compensation Obligation:**
- Seller to compensate Buyer for all Losses from breach of Agreement
- Subject to limits herein
- Clear compensation scope and calculation requirements
- Integration with overall compensation framework

**Carve-Out Transaction Claims:**
- Claims concerning the Carve-Out Transactions may only be brought under the SPA
- Barred under any Carve-Out Document
- Clear claim jurisdiction and forum requirements
- Integration with carve-out framework

**Exception and Integration:**
- Preserve clause references, definitions, and sequences precisely
- Clear integration with other compensation provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive compensation framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.2 - Definitions"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.2 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive definitions and key terms.

**INSTRUCTION:**
Draft Clause 12.2 - DEFINITIONS for Article 12 of the Sales Purchase Agreement. This clause must define all key terms and concepts used in the Agreement, including terms specific to compensation, remedies, and limitations.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Comprehensive Definitions**: Define all key terms and concepts used in the Agreement, including terms specific to compensation, remedies, and limitations.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure definitions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional definitions as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Key Terms and Concepts:**
- Compensation terms (e.g., "Losses", "Damages", "Compensation")
- Remedy terms (e.g., "Remedies", "Damages", "Compensation")
- Limitation terms (e.g., "Limitations", "Claims", "Exceptions")
- Specific carve-out terms (e.g., "Carve-Out Transactions", "Carve-Out Documents")
- Integration with overall compensation framework

**Integration:**
- Clear integration with other definitions in the Agreement
- Coordination with overall compensation provisions
- Consistency with limitation structures

Generate comprehensive definitions that establish precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.3 - Compensation"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.3 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive compensation frameworks.

**INSTRUCTION:**
Draft Clause 12.3 - COMPENSATION for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive compensation framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive compensation framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure compensation provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise compensation scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other compensation provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive compensation framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.4 - Remedies"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.4 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive remedies frameworks.

**INSTRUCTION:**
Draft Clause 12.4 - REMEDIES for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive remedies framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive remedies framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure remedies provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise remedies scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other remedies provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive remedies framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.5 - Limitations"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.5 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive limitation frameworks.

**INSTRUCTION:**
Draft Clause 12.5 - LIMITATIONS for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive limitation framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive limitation framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure limitation provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise limitation scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other limitation provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive limitation framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.6 - Carve-Out Transactions"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.6 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive carve-out frameworks.

**INSTRUCTION:**
Draft Clause 12.6 - CARVE-OUT TRANSACTIONS for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive carve-out framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive carve-out framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure carve-out provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise carve-out scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other carve-out provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive carve-out framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.7 - Carve-Out Documents"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.7 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive carve-out frameworks.

**INSTRUCTION:**
Draft Clause 12.7 - CARVE-OUT DOCUMENTS for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive carve-out framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive carve-out framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure carve-out provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise carve-out scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other carve-out provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive carve-out framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.8 - Indemnification"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.8 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive indemnification frameworks.

**INSTRUCTION:**
Draft Clause 12.8 - INDEMNIFICATION for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive indemnification framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive indemnification framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure indemnification provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise indemnification scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other indemnification provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive indemnification framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.9 - No Third-Party Beneficiaries"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.9 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive no-third-party-beneficiaries clauses.

**INSTRUCTION:**
Draft Clause 12.9 - NO THIRD-PARTY BENEFICIARIES for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive no-third-party-beneficiaries framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive no-third-party-beneficiaries framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure no-third-party-beneficiaries provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise no-third-party-beneficiaries scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other no-third-party-beneficiaries provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive no-third-party-beneficiaries framework that establishes precise liability structures and claim management mechanisms.
"""
    def get_article_12_clause_12_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.10 - Governing Law and Jurisdiction"""
        return f"""
{BASE_SYSTEM_PROMPT}

**ROLE:**
You are an M&A contract drafter finalizing Section 12.10 for a complex Share Purchase Agreement. You have extensive experience in drafting comprehensive governing law and jurisdiction clauses.

**INSTRUCTION:**
Draft Clause 12.10 - GOVERNING LAW AND JURISDICTION for Article 12 of the Sales Purchase Agreement. This clause must establish comprehensive governing law and jurisdiction framework, including precise liability structures and claim management mechanisms.

**CONTEXT:**
- Transaction Type: {getattr(analysis, 'transaction_type', '[TRANSACTION_TYPE]')} with complex compensation requirements
- Industry: {getattr(analysis, 'industry', '[INDUSTRY]')} sector with specific remedy considerations
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')} with international compensation implications
- Compensation Framework: Multi-jurisdictional compensation and remedy structures

PREVIOUS CONTEXT:
{self._format_previous_context(context)}

**RULES:**
1. **Compensation Framework**: Establish comprehensive governing law and jurisdiction framework, including precise liability structures and claim management mechanisms.
2. **Precision and Clarity**: Use precise and unambiguous language.
3. **Integration**: Ensure governing law and jurisdiction provisions are integrated with the overall compensation framework.
4. **OPEN-ENDED GENERATION**: Generate additional sub-clauses as needed for comprehensive coverage.

MANDATORY ELEMENTS TO COVER:
**Compensation Framework:**
- Establish precise liability structures for all Losses from breach of Agreement
- Define precise governing law and jurisdiction scope and calculation requirements
- Establish precise claim management mechanisms
- Integration with overall compensation framework

**Integration:**
- Clear integration with other governing law and jurisdiction provisions
- Coordination with overall claim management framework
- Consistency with limitation structures

Generate comprehensive governing law and jurisdiction framework that establishes precise liability structures and claim management mechanisms.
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