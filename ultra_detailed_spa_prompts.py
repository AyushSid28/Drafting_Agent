"""
Ultra-Detailed SPA Generation Prompts - Modular Chain Prompting Method
Professional-grade prompts for 50+ page SPA drafts with individual clause focus
Modular architecture connecting all 15 article files in sequential order
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# Import all article modules in sequential order
from prompts.article_00_introduction import Article00Introduction
from prompts.article_01_definitions import Article01Definitions
from prompts.article_02_purchase_and_sale import Article02PurchaseAndSale
from prompts.article_03_conditions import Article03Conditions
from prompts.article_04_representations import Article04Representations
from prompts.article_05_closing import Article05Closing
from prompts.article_06_warranties import Article06Warranties
from prompts.article_07_guarantor_warranties import Article07GuarantorWarranties
from prompts.article_08_buyer_warranties import Article08BuyerWarranties
from prompts.article_09_carve_out import Article09CarveOut
from prompts.article_10_undertakings import Article10Undertakings
from prompts.article_11_guarantees import Article11Guarantees
from prompts.article_12_compensation import Article12Compensation
from prompts.article_13_tax_covenant import Article13TaxCovenant
from prompts.article_14_payment import Article14Payment
from prompts.article_15_miscellaneous import Article15Miscellaneous

@dataclass
class ClauseContext:
    """Context for chain prompting across clauses"""
    previous_clauses: List[str]
    defined_terms: Dict[str, str]
    legal_themes: List[str]
    cross_references: Dict[str, List[str]]
    transaction_context: Dict[str, Any]

class UltraDetailedSPAPrompts:
    """
    Ultra-detailed chain prompting system for generating 50+ page SPA drafts.
    Modular architecture connecting all 15 article files in sequential order.
    Each clause gets its own sophisticated prompt with ROLE-INSTRUCTION-CONTEXT-RULES framework.
    """
    
    def __init__(self):
        # Initialize all article modules in sequential order
        self.article_00 = Article00Introduction()
        self.article_01 = Article01Definitions()
        self.article_02 = Article02PurchaseAndSale()
        self.article_03 = Article03Conditions()
        self.article_04 = Article04Representations()
        self.article_05 = Article05Closing()
        self.article_06 = Article06Warranties()
        self.article_07 = Article07GuarantorWarranties()
        self.article_08 = Article08BuyerWarranties()
        self.article_09 = Article09CarveOut()
        self.article_10 = Article10Undertakings()
        self.article_11 = Article11Guarantees()
        self.article_12 = Article12Compensation()
        self.article_13 = Article13TaxCovenant()
        self.article_14 = Article14Payment()
        self.article_15 = Article15Miscellaneous()
        
        # Base system prompt from the base module
        from prompts.base_system_prompt import BASE_SYSTEM_PROMPT
        self.base_system_prompt = BASE_SYSTEM_PROMPT

    # ============================================================================
    # ARTICLE 0 - INTRODUCTION AND RECITALS
    # ============================================================================
    
    def get_article_0_clause_0_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 0.1 - Introduction and Party Identification"""
        return self.article_00.get_article_0_clause_0_1_prompt(analysis, structured_fields, context)
    
    def get_article_0_clause_0_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 0.2 - Background and Recitals"""
        return self.article_00.get_article_0_clause_0_2_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 1 - DEFINITIONS AND INTERPRETATION
    # ============================================================================
    
    def get_article_1_clause_1_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.1 - Fundamental Transaction Definitions"""
        return self.article_01.get_article_1_clause_1_1_prompt(analysis, structured_fields, context)
    
    def get_article_1_clause_1_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.2 - Party and Entity Definitions"""
        return self.article_01.get_article_1_clause_1_2_prompt(analysis, structured_fields, context)
    
    def get_article_1_clause_1_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 1.3 - Financial and Valuation Constructs"""
        return self.article_01.get_article_1_clause_1_3_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 2 - PURCHASE AND SALE
    # ============================================================================
    
    def get_article_2_clause_2_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.1 - Share Purchase Analysis & Mechanics"""
        return self.article_02.get_article_2_clause_2_1_prompt(analysis, structured_fields, context)
    
    def get_article_2_clause_2_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.2 - Asset Transfer Agreement Drafting"""
        return self.article_02.get_article_2_clause_2_2_prompt(analysis, structured_fields, context)
    
    def get_article_2_clause_2_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.3 - Liability Allocation Clauses"""
        return self.article_02.get_article_2_clause_2_3_prompt(analysis, structured_fields, context)
    
    def get_article_2_clause_2_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.4 - Local Transfer Clause"""
        return self.article_02.get_article_2_clause_2_4_prompt(analysis, structured_fields, context)
    
    def get_article_2_clause_2_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 2.5 - Protective Provision - Scope Preservation"""
        return self.article_02.get_article_2_clause_2_5_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 3 - CONDITIONS
    # ============================================================================
    
    def get_article_3_clause_3_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 3.2 - Purchase Price Adjustment Mechanics"""
        return self.article_03.get_article_3_clause_3_2_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 4 - REPRESENTATIONS
    # ============================================================================
    
    def get_article_4_clause_4_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.1 - General Conditions Precedent"""
        return self.article_04.get_article_4_clause_4_1_prompt(analysis, structured_fields, context)
    
    def get_article_4_clause_4_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.2 - Cooperation and Notification Obligations - FDI Approval"""
        return self.article_04.get_article_4_clause_4_2_prompt(analysis, structured_fields, context)
    
    def get_article_4_clause_4_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.3 - Labour Union Consultation Clause"""
        return self.article_04.get_article_4_clause_4_3_prompt(analysis, structured_fields, context)
    
    def get_article_4_clause_4_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.4 - Seller's Obligations - Carve-Out and Readiness Conditions"""
        return self.article_04.get_article_4_clause_4_4_prompt(analysis, structured_fields, context)
    
    def get_article_4_clause_4_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 4.5 - Termination for Non-Satisfaction of Conditions Precedent"""
        return self.article_04.get_article_4_clause_4_5_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 5 - CLOSING
    # ============================================================================
    
    def get_article_5_clause_5_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.1 - Closing Mechanics"""
        return self.article_05.get_article_5_clause_5_1_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.2 - Closing Deliverables"""
        return self.article_05.get_article_5_clause_5_2_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.3 - Closing Conditions"""
        return self.article_05.get_article_5_clause_5_3_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.4 - Closing Procedures"""
        return self.article_05.get_article_5_clause_5_4_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.5 - Post-Closing Obligations"""
        return self.article_05.get_article_5_clause_5_5_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.6 - Closing Adjustments"""
        return self.article_05.get_article_5_clause_5_6_prompt(analysis, structured_fields, context)
    
    def get_article_5_clause_5_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 5.7 - Closing Certificates"""
        return self.article_05.get_article_5_clause_5_7_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 6 - WARRANTIES
    # ============================================================================
    
    def get_article_6_clause_6_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.1 - General Warranties"""
        return self.article_06.get_article_6_clause_6_1_prompt(analysis, structured_fields, context)
    
    def get_article_6_clause_6_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.2 - Corporate Warranties"""
        return self.article_06.get_article_6_clause_6_2_prompt(analysis, structured_fields, context)
    
    def get_article_6_clause_6_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.3 - Financial Warranties"""
        return self.article_06.get_article_6_clause_6_3_prompt(analysis, structured_fields, context)
    
    def get_article_6_clause_6_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.4 - Business Warranties"""
        return self.article_06.get_article_6_clause_6_4_prompt(analysis, structured_fields, context)
    
    def get_article_6_clause_6_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 6.5 - Compliance Warranties"""
        return self.article_06.get_article_6_clause_6_5_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 7 - GUARANTOR WARRANTIES
    # ============================================================================
    
    def get_article_7_clause_7_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 7.1 - Guarantor Corporate Warranties"""
        return self.article_07.get_article_7_clause_7_1_prompt(analysis, structured_fields, context)
    
    def get_article_7_clause_7_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 7.2 - Guarantor Authority Warranties"""
        return self.article_07.get_article_7_clause_7_2_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 8 - BUYER WARRANTIES
    # ============================================================================
    
    def get_article_8_clause_8_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 8.1 - Buyer Corporate Warranties"""
        return self.article_08.get_article_8_clause_8_1_prompt(analysis, structured_fields, context)
    
    def get_article_8_clause_8_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 8.2 - Buyer Authority Warranties"""
        return self.article_08.get_article_8_clause_8_2_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 9 - CARVE-OUT
    # ============================================================================
    
    def get_article_9_clause_9_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.1 - Carve-Out Structure"""
        return self.article_09.get_article_9_clause_9_1_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.2 - Carve-Out Mechanics"""
        return self.article_09.get_article_9_clause_9_2_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.3 - Carve-Out Assets"""
        return self.article_09.get_article_9_clause_9_3_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.4 - Carve-Out Liabilities"""
        return self.article_09.get_article_9_clause_9_4_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.5 - Carve-Out Employees"""
        return self.article_09.get_article_9_clause_9_5_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.6 - Carve-Out Contracts"""
        return self.article_09.get_article_9_clause_9_6_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.7 - Carve-Out Intellectual Property"""
        return self.article_09.get_article_9_clause_9_7_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.8 - Carve-Out Regulatory Compliance"""
        return self.article_09.get_article_9_clause_9_8_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.9 - Carve-Out Tax Considerations"""
        return self.article_09.get_article_9_clause_9_9_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.10 - Carve-Out Transition Services"""
        return self.article_09.get_article_9_clause_9_10_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.11 - Carve-Out Dispute Resolution"""
        return self.article_09.get_article_9_clause_9_11_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_12_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.12 - Carve-Out Closing Mechanics"""
        return self.article_09.get_article_9_clause_9_12_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_13_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.13 - Carve-Out Post-Closing Obligations"""
        return self.article_09.get_article_9_clause_9_13_prompt(analysis, structured_fields, context)
    
    def get_article_9_clause_9_14_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 9.14 - Carve-Out Risk Allocation"""
        return self.article_09.get_article_9_clause_9_14_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 10 - UNDERTAKINGS
    # ============================================================================
    
    def get_article_10_clause_10_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.1 - General Undertakings"""
        return self.article_10.get_article_10_clause_10_1_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.2 - Business Conduct Undertakings"""
        return self.article_10.get_article_10_clause_10_2_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.3 - Financial Undertakings"""
        return self.article_10.get_article_10_clause_10_3_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.4 - Corporate Undertakings"""
        return self.article_10.get_article_10_clause_10_4_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.5 - Compliance Undertakings"""
        return self.article_10.get_article_10_clause_10_5_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.6 - Information Undertakings"""
        return self.article_10.get_article_10_clause_10_6_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.7 - Access Undertakings"""
        return self.article_10.get_article_10_clause_10_7_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.8 - Notification Undertakings"""
        return self.article_10.get_article_10_clause_10_8_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.9 - Cooperation Undertakings"""
        return self.article_10.get_article_10_clause_10_9_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.10 - Restrictive Covenant Undertakings"""
        return self.article_10.get_article_10_clause_10_10_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.11 - Transition Undertakings"""
        return self.article_10.get_article_10_clause_10_11_prompt(analysis, structured_fields, context)
    
    def get_article_10_clause_10_12_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 10.12 - Post-Closing Undertakings"""
        return self.article_10.get_article_10_clause_10_12_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 11 - GUARANTEES
    # ============================================================================
    
    def get_article_11_clause_11_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 11.1 - Guarantee Structure"""
        return self.article_11.get_article_11_clause_11_1_prompt(analysis, structured_fields, context)
    
    def get_article_11_clause_11_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 11.2 - Guarantee Enforcement"""
        return self.article_11.get_article_11_clause_11_2_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 12 - COMPENSATION
    # ============================================================================
    
    def get_article_12_clause_12_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.1 - Compensation Framework"""
        return self.article_12.get_article_12_clause_12_1_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.2 - Compensation Calculation"""
        return self.article_12.get_article_12_clause_12_2_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.3 - Compensation Payment"""
        return self.article_12.get_article_12_clause_12_3_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.4 - Compensation Disputes"""
        return self.article_12.get_article_12_clause_12_4_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.5 - Compensation Tax Treatment"""
        return self.article_12.get_article_12_clause_12_5_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.6 - Compensation Clawback"""
        return self.article_12.get_article_12_clause_12_6_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.7 - Compensation Reporting"""
        return self.article_12.get_article_12_clause_12_7_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.8 - Compensation Compliance"""
        return self.article_12.get_article_12_clause_12_8_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.9 - Compensation Confidentiality"""
        return self.article_12.get_article_12_clause_12_9_prompt(analysis, structured_fields, context)
    
    def get_article_12_clause_12_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 12.10 - Compensation Survival"""
        return self.article_12.get_article_12_clause_12_10_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 13 - TAX COVENANT
    # ============================================================================
    
    def get_article_13_clause_13_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 13.1 - Tax Covenant Framework"""
        return self.article_13.get_article_13_clause_13_1_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 14 - PAYMENT
    # ============================================================================
    
    def get_article_14_clause_14_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.1 - Payment Mechanics"""
        return self.article_14.get_article_14_clause_14_1_prompt(analysis, structured_fields, context)
    
    def get_article_14_clause_14_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.2 - Payment Timing"""
        return self.article_14.get_article_14_clause_14_2_prompt(analysis, structured_fields, context)
    
    def get_article_14_clause_14_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.3 - Payment Method"""
        return self.article_14.get_article_14_clause_14_3_prompt(analysis, structured_fields, context)
    
    def get_article_14_clause_14_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.4 - Payment Currency"""
        return self.article_14.get_article_14_clause_14_4_prompt(analysis, structured_fields, context)
    
    def get_article_14_clause_14_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 14.5 - Payment Disputes"""
        return self.article_14.get_article_14_clause_14_5_prompt(analysis, structured_fields, context)

    # ============================================================================
    # ARTICLE 15 - MISCELLANEOUS
    # ============================================================================
    
    def get_article_15_clause_15_1_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.1 - General Provisions"""
        return self.article_15.get_article_15_clause_15_1_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_2_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.2 - Notices"""
        return self.article_15.get_article_15_clause_15_2_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_3_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.3 - Governing Law"""
        return self.article_15.get_article_15_clause_15_3_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_4_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.4 - Jurisdiction"""
        return self.article_15.get_article_15_clause_15_4_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_5_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.5 - Dispute Resolution"""
        return self.article_15.get_article_15_clause_15_5_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_6_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.6 - Confidentiality"""
        return self.article_15.get_article_15_clause_15_6_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_7_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.7 - Entire Agreement"""
        return self.article_15.get_article_15_clause_15_7_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_8_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.8 - Amendments"""
        return self.article_15.get_article_15_clause_15_8_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_9_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.9 - Waivers"""
        return self.article_15.get_article_15_clause_15_9_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_10_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.10 - Severability"""
        return self.article_15.get_article_15_clause_15_10_prompt(analysis, structured_fields, context)
    
    def get_article_15_clause_15_11_prompt(self, analysis: Any, structured_fields: Dict[str, Any], context: ClauseContext) -> str:
        """Clause 15.11 - Counterparts"""
        return self.article_15.get_article_15_clause_15_11_prompt(analysis, structured_fields, context)

    # ============================================================================
    # UTILITY METHODS
    # ============================================================================
    
    def _format_structured_fields_advanced(self, structured_fields: Dict[str, Any]) -> str:
        """Format structured fields for prompt injection"""
        if not structured_fields:
            return "No structured fields provided"
        formatted = []
        for key, value in structured_fields.items():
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

    def get_total_clauses(self) -> int:
        """Get total number of clauses across all articles"""
        return 85  # Total clauses across all 15 articles

    def get_section_info(self, section_number: int) -> Dict[str, Any]:
        """Get information about a specific section"""
        section_info = {
            1: {"name": "Definitions", "clauses": 3},
            2: {"name": "Purchase and Sale", "clauses": 5},
            3: {"name": "Conditions", "clauses": 1},
            4: {"name": "Representations", "clauses": 5},
            5: {"name": "Closing", "clauses": 7},
            6: {"name": "Warranties", "clauses": 5},
            7: {"name": "Guarantor Warranties", "clauses": 2},
            8: {"name": "Buyer Warranties", "clauses": 2},
            9: {"name": "Carve-Out", "clauses": 14},
            10: {"name": "Undertakings", "clauses": 12},
            11: {"name": "Guarantees", "clauses": 2},
            12: {"name": "Compensation", "clauses": 10},
            13: {"name": "Tax Covenant", "clauses": 1},
            14: {"name": "Payment", "clauses": 5},
            15: {"name": "Miscellaneous", "clauses": 11}
        }
        return section_info.get(section_number, {"name": "Unknown", "clauses": 0})

 