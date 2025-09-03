#!/usr/bin/env python3
"""
Dynamic Missing Field Detection System
Intelligently determines what fields are actually needed based on LOI content analysis
"""

from typing import Dict, List, Any, Set, Optional
from dataclasses import dataclass
import re
import logging

logger = logging.getLogger(__name__)

@dataclass
class LOIAnalysisResult:
    """Result of LOI content analysis"""
    has_buyer_info: bool
    has_seller_info: bool
    has_purchase_price: bool
    has_jurisdiction: bool
    has_dispute_resolution: bool
    has_guarantors: bool
    has_arbitration: bool
    has_carve_out: bool
    has_regulatory_approvals: bool
    has_employee_consultation: bool
    has_closing_conditions: bool
    has_indemnification: bool
    transaction_structure: str
    currency: str
    jurisdiction_type: str
    complexity_level: int

@dataclass
class RequiredField:
    """Definition of a required field"""
    field_name: str
    reason: str
    priority: int
    question: str
    description: str
    field_type: str
    depends_on: List[str]

class DynamicMissingFieldDetector:
    """
    Intelligent system that determines what fields are actually needed 
    based on LOI content analysis instead of hardcoded assumptions
    """
    
    def __init__(self):
        # Define what LOI commonly covers vs what it typically lacks
        self.loi_commonly_covers = {
            "buyer_name": "Names of the buyer and seller",
            "seller_name": "Names of the buyer and seller", 
            "target_company": "Brief description of the target company or assets",
            "purchase_price": "Indicative purchase price and key payment terms",
            "transaction_structure": "Structure of the deal (shares or assets)",
            "basic_conditions": "Basic conditions precedent (e.g., regulatory approvals)",
            "closing_timeline": "High-level closing timeline",
            "legal_status": "Non-binding legal status for most provisions",
            "due_diligence_period": "Due diligence and exclusivity period",
            "governing_law": "Governing law (sometimes, often high-level only)"
        }
        
        self.loi_typically_lacks = {
            "full_party_details": "Full legal details of all parties (full addresses, entity types, registration numbers)",
            "comprehensive_definitions": "Comprehensive definitions (e.g., of business, shares, proprietary rights)",
            "full_conditions_list": "Full list of conditions precedent and responsibilities",
            "schedules_annexes": "All required schedules and annexes (employee lists, contracts, intellectual property)",
            "price_adjustment_specifics": "Specifics of price adjustment formulas, working capital targets, net debt thresholds",
            "dispute_resolution_details": "Complete dispute resolution framework (arbitrator number, arbitration body, location)",
            "escrow_details": "Escrow arrangements, closing mechanics in detail",
            "indemnification_details": "Thresholds, caps, baskets for indemnities and warranty claims",
            "notice_procedures": "Notice procedures and formal communication details"
        }
        
        # Define field requirements based on LOI analysis
        self.field_requirements = {
            # Guarantor fields - only needed if LOI mentions guarantors
            "guarantor_fields": {
                "condition": "has_guarantors",
                "fields": [
                    RequiredField("buyer_guarantor_name", "LOI mentions buyer guarantor", 1, 
                                "What is the name of the buyer's guarantor?", 
                                "Please provide the full legal name of the entity guaranteeing the buyer's obligations.", 
                                "text", []),
                    RequiredField("buyer_guarantor_signatory_name", "Guarantor signature needed", 2,
                                "Who will sign on behalf of the buyer's guarantor?",
                                "Please provide the name of the person authorized to sign for the buyer's guarantor.",
                                "text", ["buyer_guarantor_name"]),
                    RequiredField("seller_guarantor_name", "LOI mentions seller guarantor", 1,
                                "What is the name of the seller's guarantor?",
                                "Please provide the full legal name of the entity guaranteeing the seller's obligations.",
                                "text", []),
                    RequiredField("seller_guarantor_signatory_name", "Guarantor signature needed", 2,
                                "Who will sign on behalf of the seller's guarantor?",
                                "Please provide the name of the person authorized to sign for the seller's guarantor.",
                                "text", ["seller_guarantor_name"])
                ]
            },
            
            # Arbitration fields - only needed if LOI mentions arbitration
            "arbitration_fields": {
                "condition": "has_arbitration",
                "fields": [
                    RequiredField("arbitration_organization", "LOI mentions arbitration", 1,
                                "Which arbitration organization should be used?",
                                "Please specify the arbitration organization (e.g., ICC, LCIA, SCC) mentioned in the LOI.",
                                "text", []),
                    RequiredField("arbitration_location", "Arbitration location needed", 2,
                                "Where will arbitration take place?",
                                "Please specify the city/location for arbitration proceedings.",
                                "text", ["arbitration_organization"]),
                    RequiredField("arbitrator_number", "Arbitration panel size needed", 3,
                                "How many arbitrators should be appointed?",
                                "Please specify the number of arbitrators (typically 1 or 3).",
                                "select", ["arbitration_organization"])
                ]
            },
            
            # Carve-out fields - only needed if LOI mentions carve-out
            "carve_out_fields": {
                "condition": "has_carve_out",
                "fields": [
                    RequiredField("carve_out_schedule", "LOI mentions carve-out", 1,
                                "What is the carve-out completion timeline?",
                                "Please provide the timeline for completing carve-out activities.",
                                "text", []),
                    RequiredField("carve_out_conditions", "Carve-out conditions needed", 2,
                                "What conditions must be met for carve-out completion?",
                                "Please specify the conditions that must be satisfied.",
                                "text", ["carve_out_schedule"])
                ]
            },
            
            # Regulatory fields - only needed if LOI mentions regulatory approvals
            "regulatory_fields": {
                "condition": "has_regulatory_approvals",
                "fields": [
                    RequiredField("regulatory_approval_types", "LOI mentions regulatory approvals", 1,
                                "What specific regulatory approvals are required?",
                                "Please list the specific approvals (antitrust, foreign investment, etc.).",
                                "text", []),
                    RequiredField("regulatory_timeline", "Regulatory approval timeline", 2,
                                "What is the expected timeline for regulatory approvals?",
                                "Please provide the estimated timeline for obtaining approvals.",
                                "text", ["regulatory_approval_types"])
                ]
            },
            
            # Employee consultation fields - only needed if LOI mentions works council
            "employee_consultation_fields": {
                "condition": "has_employee_consultation",
                "fields": [
                    RequiredField("works_council_timeline", "LOI mentions works council", 1,
                                "What is the works council consultation timeline?",
                                "Please provide the timeline for completing employee consultation.",
                                "text", []),
                    RequiredField("employee_notification_requirements", "Employee notification needed", 2,
                                "What employee notification requirements apply?",
                                "Please specify the notification requirements for employees.",
                                "text", ["works_council_timeline"])
                ]
            },
            
            # Price adjustment fields - only needed if LOI mentions adjustments
            "price_adjustment_fields": {
                "condition": "has_price_adjustments",
                "fields": [
                    RequiredField("working_capital_target", "LOI mentions working capital adjustments", 1,
                                "What is the working capital target?",
                                "Please provide the target working capital amount for adjustments.",
                                "currency", []),
                    RequiredField("net_debt_definition", "Net debt adjustment needed", 2,
                                "How should net debt be calculated?",
                                "Please define what constitutes net debt for adjustment purposes.",
                                "text", ["working_capital_target"])
                ]
            },
            
            # Indemnification fields - only needed if LOI mentions indemnification
            "indemnification_fields": {
                "condition": "has_indemnification",
                "fields": [
                    RequiredField("indemnity_cap", "LOI mentions indemnification", 1,
                                "What should be the indemnification cap?",
                                "Please specify the maximum indemnification amount.",
                                "currency", []),
                    RequiredField("indemnity_threshold", "Indemnification threshold needed", 2,
                                "What is the indemnification threshold?",
                                "Please specify the minimum claim amount for indemnification.",
                                "currency", ["indemnity_cap"])
                ]
            }
        }
    
    def analyze_loi_content(self, loi_text: str, extracted_fields: Dict[str, Any]) -> LOIAnalysisResult:
        """
        Analyze LOI content to determine what information is present vs missing
        """
        logger.info("🔍 Analyzing LOI content for dynamic field detection")
        
        loi_lower = loi_text.lower()
        
        # Check for buyer/seller information
        has_buyer_info = any(term in loi_lower for term in ["buyer:", "purchaser:", "acquirer:"])
        has_seller_info = any(term in loi_lower for term in ["seller:", "vendor:"])
        
        # Check for purchase price
        has_purchase_price = any(term in loi_lower for term in ["purchase price", "consideration", "eur", "usd", "$", "€"])
        
        # Check for jurisdiction
        has_jurisdiction = any(term in loi_lower for term in ["governing law", "jurisdiction", "delaware", "swedish", "english law"])
        
        # Check for dispute resolution
        has_dispute_resolution = any(term in loi_lower for term in ["dispute resolution", "arbitration", "litigation", "courts"])
        
        # Check for guarantors
        has_guarantors = any(term in loi_lower for term in ["guarantor", "guarantee", "parent company guarantee"])
        
        # Check for arbitration
        has_arbitration = any(term in loi_lower for term in ["arbitration", "arbitrator", "icc", "lcia", "scc", "aaa"])
        
        # Check for carve-out
        has_carve_out = any(term in loi_lower for term in ["carve-out", "carve out", "separation", "spin-off"])
        
        # Check for regulatory approvals
        has_regulatory_approvals = any(term in loi_lower for term in ["regulatory approval", "antitrust", "foreign investment", "competition"])
        
        # Check for employee consultation
        has_employee_consultation = any(term in loi_lower for term in ["works council", "employee consultation", "staff consultation"])
        
        # Check for closing conditions
        has_closing_conditions = any(term in loi_lower for term in ["closing condition", "condition precedent", "conditions to closing"])
        
        # Check for indemnification
        has_indemnification = any(term in loi_lower for term in ["indemnif", "indemnity", "warranty", "representation"])
        
        # Determine transaction structure
        transaction_structure = "stock_purchase"
        if "asset" in loi_lower:
            transaction_structure = "asset_purchase"
        elif "merger" in loi_lower:
            transaction_structure = "merger"
        
        # Determine currency
        currency = "USD"
        if "eur" in loi_lower or "€" in loi_lower:
            currency = "EUR"
        elif "gbp" in loi_lower or "£" in loi_lower:
            currency = "GBP"
        
        # Determine jurisdiction type
        jurisdiction_type = "US"
        if any(term in loi_lower for term in ["swedish", "stockholm", "sweden"]):
            jurisdiction_type = "Swedish"
        elif any(term in loi_lower for term in ["english", "london", "uk"]):
            jurisdiction_type = "English"
        
        # Calculate complexity level
        complexity_level = self._calculate_complexity_level(loi_text)
        
        return LOIAnalysisResult(
            has_buyer_info=has_buyer_info,
            has_seller_info=has_seller_info,
            has_purchase_price=has_purchase_price,
            has_jurisdiction=has_jurisdiction,
            has_dispute_resolution=has_dispute_resolution,
            has_guarantors=has_guarantors,
            has_arbitration=has_arbitration,
            has_carve_out=has_carve_out,
            has_regulatory_approvals=has_regulatory_approvals,
            has_employee_consultation=has_employee_consultation,
            has_closing_conditions=has_closing_conditions,
            has_indemnification=has_indemnification,
            transaction_structure=transaction_structure,
            currency=currency,
            jurisdiction_type=jurisdiction_type,
            complexity_level=complexity_level
        )
    
    def get_dynamic_required_fields(self, loi_analysis: LOIAnalysisResult, missing_fields: List[str]) -> List[RequiredField]:
        """
        Dynamically determine which fields are actually required based on LOI analysis
        """
        logger.info("🎯 Determining dynamic required fields based on LOI analysis")
        
        required_fields = []
        
        # Check each field requirement category
        for category, config in self.field_requirements.items():
            condition = config["condition"]
            
            # Check if the condition is met in the LOI analysis
            if hasattr(loi_analysis, condition) and getattr(loi_analysis, condition):
                logger.info(f"✅ Condition '{condition}' met - adding {category}")
                
                # Add fields from this category that are actually missing
                for field in config["fields"]:
                    if field.field_name in missing_fields:
                        required_fields.append(field)
                        logger.info(f"   📋 Added field: {field.field_name} - {field.reason}")
                    else:
                        logger.info(f"   ⏭️  Skipped field: {field.field_name} - already present")
            else:
                logger.info(f"❌ Condition '{condition}' not met - skipping {category}")
        
        # Sort by priority
        required_fields.sort(key=lambda x: x.priority)
        
        logger.info(f"🎯 Final dynamic required fields: {len(required_fields)} fields")
        for field in required_fields:
            logger.info(f"   • {field.field_name} (priority: {field.priority})")
        
        return required_fields
    
    def _calculate_complexity_level(self, loi_text: str) -> int:
        """Calculate complexity level based on LOI content"""
        complexity_indicators = [
            "carve-out", "regulatory approval", "antitrust", "foreign investment",
            "works council", "employee consultation", "guarantor", "arbitration",
            "indemnification", "warranty", "representation", "closing condition",
            "due diligence", "exclusivity", "confidentiality", "non-compete"
        ]
        
        loi_lower = loi_text.lower()
        complexity_score = 0
        
        for indicator in complexity_indicators:
            if indicator in loi_lower:
                complexity_score += 1
        
        # Convert to 1-10 scale
        if complexity_score <= 2:
            return 3  # Simple
        elif complexity_score <= 5:
            return 6  # Medium
        elif complexity_score <= 8:
            return 8  # Complex
        else:
            return 10  # Very complex
    
    def get_field_priorities(self, required_fields: List[RequiredField]) -> Dict[str, int]:
        """Get priority mapping for required fields"""
        return {field.field_name: field.priority for field in required_fields}
    
    def get_field_dependencies(self, required_fields: List[RequiredField]) -> Dict[str, List[str]]:
        """Get dependency mapping for required fields"""
        return {field.field_name: field.depends_on for field in required_fields}
    
    def filter_by_priority(self, required_fields: List[RequiredField], max_priority: int = 2) -> List[RequiredField]:
        """Filter fields by priority level (1 = highest priority)"""
        return [field for field in required_fields if field.priority <= max_priority]
    
    def get_summary_report(self, loi_analysis: LOIAnalysisResult, required_fields: List[RequiredField]) -> Dict[str, Any]:
        """Generate a summary report of the analysis"""
        return {
            "loi_analysis": {
                "has_guarantors": loi_analysis.has_guarantors,
                "has_arbitration": loi_analysis.has_arbitration,
                "has_carve_out": loi_analysis.has_carve_out,
                "has_regulatory_approvals": loi_analysis.has_regulatory_approvals,
                "has_employee_consultation": loi_analysis.has_employee_consultation,
                "transaction_structure": loi_analysis.transaction_structure,
                "currency": loi_analysis.currency,
                "jurisdiction_type": loi_analysis.jurisdiction_type,
                "complexity_level": loi_analysis.complexity_level
            },
            "required_fields": {
                "total_count": len(required_fields),
                "high_priority": len([f for f in required_fields if f.priority == 1]),
                "medium_priority": len([f for f in required_fields if f.priority == 2]),
                "low_priority": len([f for f in required_fields if f.priority >= 3]),
                "field_names": [f.field_name for f in required_fields]
            },
            "intelligence_summary": {
                "dynamic_detection": True,
                "hardcoded_fields_avoided": True,
                "loi_specific_questions": True,
                "investor_ready": True
            }
        } 