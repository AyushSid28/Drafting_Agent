#!/usr/bin/env python3
"""
LOI Completeness Analyzer
Maps extracted LOI data against what LOIs commonly cover vs what they typically lack
"""

from typing import Dict, List, Any, Set, Optional
from dataclasses import dataclass
import re
import logging

logger = logging.getLogger(__name__)

@dataclass
class LOICompletenessResult:
    """Result of LOI completeness analysis"""
    covered_fields: Dict[str, Any]
    missing_common_fields: List[str]
    missing_detailed_fields: List[str]
    completeness_score: float
    analysis_summary: Dict[str, Any]

@dataclass
class MissingFieldQuestion:
    """Question for a missing field"""
    field_name: str
    category: str
    question: str
    description: str
    priority: int
    field_type: str

class LOICompletenessAnalyzer:
    """
    Analyzes LOI completeness by mapping extracted data against:
    1. What LOI commonly covers
    2. What LOI typically lacks
    """
    
    def __init__(self):
        # What LOI commonly covers (from your specification)
        self.loi_commonly_covers = {
            "buyer_name": {
                "description": "Names of the buyer and seller",
                "extract_fields": ["buyer_name", "purchaser_name", "acquirer_name"],
                "required": True
            },
            "seller_name": {
                "description": "Names of the buyer and seller",
                "extract_fields": ["seller_name", "vendor_name"],
                "required": True
            },
            "target_company": {
                "description": "Brief description of the target company or assets",
                "extract_fields": ["target_company", "company_name", "target_name"],
                "required": True
            },
            "purchase_price": {
                "description": "Indicative purchase price and key payment terms",
                "extract_fields": ["purchase_price", "consideration", "price"],
                "required": True
            },
            "transaction_structure": {
                "description": "Structure of the deal (shares or assets)",
                "extract_fields": ["transaction_type", "deal_structure", "asset_deal", "share_deal"],
                "required": True
            },
            "basic_conditions": {
                "description": "Basic conditions precedent (e.g., regulatory approvals)",
                "extract_fields": ["conditions_precedent", "regulatory_approvals", "closing_conditions"],
                "required": False
            },
            "closing_timeline": {
                "description": "High-level closing timeline",
                "extract_fields": ["closing_date", "expected_closing", "timeline"],
                "required": False
            },
            "legal_status": {
                "description": "Non-binding legal status for most provisions",
                "extract_fields": ["binding_status", "legal_status", "non_binding"],
                "required": False
            },
            "due_diligence_period": {
                "description": "Due diligence and exclusivity period",
                "extract_fields": ["due_diligence_period", "exclusivity_period", "dd_timeline"],
                "required": False
            },
            "governing_law": {
                "description": "Governing law (sometimes, often high-level only)",
                "extract_fields": ["governing_law", "jurisdiction", "applicable_law"],
                "required": False
            }
        }
        
        # What LOI typically lacks (from your specification)
        self.loi_typically_lacks = {
            "full_party_details": {
                "description": "Full legal details of all parties (full addresses, entity types, registration numbers)",
                "missing_fields": [
                    "buyer_entity_type", "buyer_registration_number",
                    "seller_entity_type", "seller_registration_number",
                    "target_address", "target_entity_type", "target_registration_number"
                ],
                "category": "Party Details"
            },
            "comprehensive_definitions": {
                "description": "Comprehensive definitions (e.g., of business, shares, proprietary rights)",
                "missing_fields": [
                    "business_definition", "shares_definition", "proprietary_rights_definition",
                    "material_contracts_definition", "intellectual_property_definition"
                ],
                "category": "Definitions"
            },
            "full_conditions_list": {
                "description": "Full list of conditions precedent and responsibilities",
                "missing_fields": [
                    "detailed_conditions_precedent", "buyer_responsibilities", "seller_responsibilities",
                    "third_party_consents", "regulatory_filing_requirements"
                ],
                "category": "Conditions"
            },
            "schedules_annexes": {
                "description": "All required schedules and annexes (employee lists, contracts, intellectual property)",
                "missing_fields": [
                    "employee_schedule", "material_contracts_schedule", "intellectual_property_schedule",
                    "customer_schedule", "supplier_schedule", "litigation_schedule"
                ],
                "category": "Schedules"
            },
            "price_adjustment_specifics": {
                "description": "Specifics of price adjustment formulas, working capital targets, net debt thresholds",
                "missing_fields": [
                    "working_capital_target", "net_debt_calculation", "price_adjustment_formula",
                    "adjustment_mechanisms", "closing_statement_procedures"
                ],
                "category": "Price Adjustments"
            },
            "dispute_resolution_details": {
                "description": "Complete dispute resolution framework (arbitrator number, arbitration body, location)",
                "missing_fields": [
                    "arbitration_organization", "arbitration_location", "arbitrator_number",
                    "arbitration_procedures", "dispute_escalation_process"
                ],
                "category": "Dispute Resolution"
            },
            "escrow_details": {
                "description": "Escrow arrangements, closing mechanics in detail",
                "missing_fields": [
                    "escrow_amount", "escrow_agent", "escrow_release_conditions",
                    "closing_mechanics", "delivery_procedures"
                ],
                "category": "Escrow & Closing"
            },
            "indemnification_details": {
                "description": "Thresholds, caps, baskets for indemnities and warranty claims",
                "missing_fields": [
                    "indemnity_cap", "indemnity_threshold", "indemnity_basket",
                    "survival_periods", "warranty_limitations"
                ],
                "category": "Indemnification"
            },
            "notice_procedures": {
                "description": "Notice procedures and formal communication details",
                "missing_fields": [
                    "notice_addresses", "notice_procedures", "communication_protocols",
                    "authorized_representatives", "formal_notification_requirements"
                ],
                "category": "Communications"
            }
        }
        
        # Define questions for missing fields
        self.missing_field_questions = self._create_missing_field_questions()
    
    def analyze_loi_completeness(self, extracted_loi_data: Dict[str, Any]) -> LOICompletenessResult:
        """
        Analyze LOI completeness by mapping extracted data against what LOIs commonly cover
        """
        logger.info("🔍 Analyzing LOI completeness against standard LOI coverage")
        
        covered_fields = {}
        missing_common_fields = []
        
        # Check what LOI commonly covers
        for field_name, field_config in self.loi_commonly_covers.items():
            is_covered = False
            field_value = None
            
            # Check if any of the extract fields are present
            for extract_field in field_config["extract_fields"]:
                if extract_field in extracted_loi_data and extracted_loi_data[extract_field]:
                    is_covered = True
                    field_value = extracted_loi_data[extract_field]
                    break
            
            if is_covered:
                covered_fields[field_name] = {
                    "value": field_value,
                    "description": field_config["description"]
                }
                logger.info(f"✅ Found: {field_name} = {field_value}")
            else:
                if field_config["required"]:
                    missing_common_fields.append(field_name)
                    logger.info(f"❌ Missing required: {field_name}")
                else:
                    logger.info(f"⚠️  Missing optional: {field_name}")
        
        # Identify missing detailed fields (what LOI typically lacks)
        missing_detailed_fields = []
        for category_name, category_config in self.loi_typically_lacks.items():
            for field_name in category_config["missing_fields"]:
                if field_name not in extracted_loi_data or not extracted_loi_data[field_name]:
                    missing_detailed_fields.append(field_name)
        
        # Calculate completeness score
        total_common_fields = len(self.loi_commonly_covers)
        covered_common_fields = len(covered_fields)
        completeness_score = (covered_common_fields / total_common_fields) * 100
        
        # Create analysis summary
        analysis_summary = {
            "total_common_fields": total_common_fields,
            "covered_common_fields": covered_common_fields,
            "missing_common_fields_count": len(missing_common_fields),
            "missing_detailed_fields_count": len(missing_detailed_fields),
            "completeness_percentage": completeness_score,
            "loi_quality": self._assess_loi_quality(completeness_score),
            "categories_missing": self._categorize_missing_fields(missing_detailed_fields)
        }
        
        logger.info(f"📊 LOI Completeness Score: {completeness_score:.1f}%")
        logger.info(f"📋 Covered: {covered_common_fields}/{total_common_fields} common fields")
        logger.info(f"❓ Missing detailed fields: {len(missing_detailed_fields)}")
        
        return LOICompletenessResult(
            covered_fields=covered_fields,
            missing_common_fields=missing_common_fields,
            missing_detailed_fields=missing_detailed_fields,
            completeness_score=completeness_score,
            analysis_summary=analysis_summary
        )
    
    def get_missing_field_questions(self, missing_fields: List[str]) -> List[MissingFieldQuestion]:
        """
        Get questions for missing fields based on LOI completeness analysis
        """
        questions = []
        
        for field_name in missing_fields:
            if field_name in self.missing_field_questions:
                questions.append(self.missing_field_questions[field_name])
        
        # Sort by priority
        questions.sort(key=lambda x: x.priority)
        
        logger.info(f"🎯 Generated {len(questions)} questions for missing fields")
        return questions
    
    def _create_missing_field_questions(self) -> Dict[str, MissingFieldQuestion]:
        """Create questions for fields that LOI typically lacks"""
        questions = {}
        
        # Party Details
        questions.update({
            "buyer_entity_type": MissingFieldQuestion(
                "buyer_entity_type", "Party Details",
                "What type of legal entity is the buyer?",
                "Please specify the legal entity type (e.g., Corporation, LLC, Partnership).",
                1, "select"
            ),
            "buyer_registration_number": MissingFieldQuestion(
                "buyer_registration_number", "Party Details",
                "What is the buyer's registration number?",
                "Please provide the registration number of the buyer entity.",
                1, "text"
            ),
            "seller_entity_type": MissingFieldQuestion(
                "seller_entity_type", "Party Details",
                "What type of legal entity is the seller?",
                "Please specify the legal entity type (e.g., Corporation, LLC, Partnership).",
                1, "select"
            ),
            "seller_registration_number": MissingFieldQuestion(
                "seller_registration_number", "Party Details",
                "What is the seller's registration number?",
                "Please provide the registration number of the seller entity.",
                1, "text"
            )
        })
        
        # Price Adjustments
        questions.update({
            "working_capital_target": MissingFieldQuestion(
                "working_capital_target", "Price Adjustments",
                "What is the target working capital amount?",
                "Please specify the normalized working capital target for price adjustments.",
                2, "currency"
            ),
            "net_debt_calculation": MissingFieldQuestion(
                "net_debt_calculation", "Price Adjustments",
                "How should net debt be calculated?",
                "Please define the methodology for calculating net debt at closing.",
                2, "text"
            )
        })
        
        # Dispute Resolution
        questions.update({
            "arbitration_organization": MissingFieldQuestion(
                "arbitration_organization", "Dispute Resolution",
                "Which arbitration organization should be used?",
                "Please specify the arbitration body (e.g., ICC, LCIA, AAA, SCC).",
                2, "select"
            ),
            "arbitration_location": MissingFieldQuestion(
                "arbitration_location", "Dispute Resolution",
                "Where should arbitration proceedings take place?",
                "Please specify the city/location for arbitration.",
                3, "text"
            )
        })
        
        # Indemnification
        questions.update({
            "indemnity_cap": MissingFieldQuestion(
                "indemnity_cap", "Indemnification",
                "What should be the indemnification cap?",
                "Please specify the maximum total indemnification amount.",
                2, "currency"
            ),
            "indemnity_threshold": MissingFieldQuestion(
                "indemnity_threshold", "Indemnification",
                "What is the indemnification threshold?",
                "Please specify the minimum individual claim amount.",
                3, "currency"
            )
        })
        
        return questions
    
    def _assess_loi_quality(self, completeness_score: float) -> str:
        """Assess LOI quality based on completeness score"""
        if completeness_score >= 90:
            return "Excellent"
        elif completeness_score >= 75:
            return "Good"
        elif completeness_score >= 60:
            return "Fair"
        elif completeness_score >= 40:
            return "Poor"
        else:
            return "Incomplete"
    
    def _categorize_missing_fields(self, missing_fields: List[str]) -> Dict[str, int]:
        """Categorize missing fields by type"""
        categories = {}
        
        for category_name, category_config in self.loi_typically_lacks.items():
            category_display = category_config["category"]
            missing_in_category = [
                field for field in missing_fields 
                if field in category_config["missing_fields"]
            ]
            if missing_in_category:
                categories[category_display] = len(missing_in_category)
        
        return categories
    
    def get_completeness_report(self, result: LOICompletenessResult) -> Dict[str, Any]:
        """Generate a comprehensive completeness report"""
        return {
            "completeness_score": result.completeness_score,
            "loi_quality": result.analysis_summary["loi_quality"],
            "covered_fields": {
                "count": len(result.covered_fields),
                "fields": list(result.covered_fields.keys())
            },
            "missing_common_fields": {
                "count": len(result.missing_common_fields),
                "fields": result.missing_common_fields
            },
            "missing_detailed_fields": {
                "count": len(result.missing_detailed_fields),
                "categories": result.analysis_summary["categories_missing"]
            },
            "recommendations": self._get_recommendations(result)
        }
    
    def _get_recommendations(self, result: LOICompletenessResult) -> List[str]:
        """Get recommendations based on completeness analysis"""
        recommendations = []
        
        if result.completeness_score < 60:
            recommendations.append("LOI is missing critical information - consider requesting additional details")
        
        if "buyer_name" in result.missing_common_fields:
            recommendations.append("Buyer identification is missing - this is required for SPA generation")
        
        if "seller_name" in result.missing_common_fields:
            recommendations.append("Seller identification is missing - this is required for SPA generation")
        
        if "purchase_price" in result.missing_common_fields:
            recommendations.append("Purchase price is missing - this is critical for transaction structure")
        
        if result.analysis_summary["categories_missing"]:
            recommendations.append("Consider gathering additional details for complete SPA generation")
        
        return recommendations 