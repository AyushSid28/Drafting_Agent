"""
Data Mapping Service for SPA Generation
Transforms extracted JSON data into SPA-ready format with proper placeholder replacement
"""

from typing import Dict, Any, Optional, List
import re
import logging
from datetime import datetime

class DataMappingService:
    """Service to map extracted data to SPA generation format"""
    
    def __init__(self):
        self.field_mappings = self._initialize_field_mappings()
        self.placeholder_mappings = self._initialize_placeholder_mappings()
    
    def _initialize_field_mappings(self) -> Dict[str, str]:
        """Initialize mappings between extracted field names and SPA field names"""
        return {
            # Core Transaction Details
            "Seller": "seller_name",
            "Buyer": "buyer_name", 
            "Target Company": "target_company_name",
            "Transaction Type": "transaction_type",
            
            # Financial Details
            "Enterprise Value / Price": "purchase_price",
            "Cash at Closing / Deferred": "payment_structure",
            "Purchase Price Adjustments": "price_adjustments",
            "Net Debt & Working Capital": "net_debt_working_capital",
            
            # Timeline
            "Closing Date / Longstop": "closing_date",
            
            # Legal and Regulatory
            "Governing Law / Dispute Forum": "governing_law",
            "Regulatory Approvals": "regulatory_approvals",
            
            # Parties and Guarantors
            "Seller's Guarantor": "seller_guarantor",
            "Buyer's Guarantor": "buyer_guarantor",
            "Seller Address": "seller_address",
            "Buyer Address": "buyer_address",
            
            # Commercial and Operational
            "Material Contracts": "material_contracts",
            "Included Contracts / Leases": "included_contracts",
            "Employees / Retention Agreements": "employee_matters",
            "Benefit Plans": "benefit_plans",
            
            # Risk and Compliance
            "Litigation / Claims": "litigation_claims",
            "Indemnified Party / Claim": "indemnification",
            "Data Protection Legislation": "data_protection",
            
            # Assets and Liabilities
            "Included Assets / Liabilities": "included_assets_liabilities",
            "Included IPR": "intellectual_property",
            "Carve-Out Entities": "carve_out_entities",
            "Carve-Out Plan / Step Plan": "carve_out_plan",
            
            # Other
            "Professional Advisors": "professional_advisors",
            "Knowledge Group": "knowledge_group",
            "Audited Accounts": "audited_accounts",
            "Commercial Contracts": "commercial_contracts"
        }
    
    def _initialize_placeholder_mappings(self) -> Dict[str, List[str]]:
        """Initialize common placeholders that should be replaced in SPA templates"""
        return {
            "seller_name": ["[SELLER]", "SELLER_NAME"],
            "buyer_name": ["[BUYER]", "BUYER_NAME"],
            "target_company_name": ["[TARGET]", "[TARGET_COMPANY]", "TARGET_COMPANY"],
            "payment_structure": ["[PURCHASE_PRICE]", "[PAYMENT_STRUCTURE]", "[●]", "●", "PURCHASE_PRICE"],
            "purchase_price": ["[PURCHASE_PRICE]", "[●]", "●", "PURCHASE_PRICE"],
            "closing_date": ["[CLOSING_DATE]", "[●]", "●", "CLOSING_DATE"],
            "governing_law": ["[JURISDICTION]", "[GOVERNING_LAW]", "[●]", "●"],
            "seller_guarantor": ["[SELLER_GUARANTOR]", "[●]", "●"],
            "buyer_guarantor": ["[BUYER_GUARANTOR]", "[●]", "●"],
            "seller_address": ["[SELLER_ADDRESS]", "[●]", "●"],
            "buyer_address": ["[BUYER_ADDRESS]", "[●]", "●"],
            "material_contracts": ["[MATERIAL_CONTRACTS]", "[●]", "●"],
            "regulatory_approvals": ["[REGULATORY_APPROVALS]", "[●]", "●"],
            "indemnification": ["[INDEMNIFICATION]", "[●]", "●"],
            "price_adjustments": ["[PURCHASE_PRICE_ADJUSTMENTS]", "[PRICE_ADJUSTMENTS]", "[●]", "●"]
        }
    
    def extract_clean_data(self, final_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract clean, normalized data from final_data for SPA generation"""
        clean_data = {}
        
        if not final_data or "found_fields" not in final_data:
            return clean_data
        
        found_fields = final_data["found_fields"]
        
        # Map fields with enhanced currency handling
        field_mappings = {
            "Seller": "seller_name",
            "Buyer": "buyer_name", 
            "Buyer Address": "buyer_address",
            "Seller Address": "seller_address",
            "Target Company": "target_company_name",
            "Enterprise Value / Price": "purchase_price",  # Enhanced currency handling
            "Cash at Closing / Deferred": "payment_structure",
            "Purchase Price Adjustments": "price_adjustments",
            "Closing Date / Longstop": "closing_date",
            "Governing Law / Dispute Forum": "governing_law",
            "Regulatory Approvals": "regulatory_approvals",
            "Indemnified Party / Claim": "indemnification_details"
        }
        
        for field_name, clean_key in field_mappings.items():
            if field_name in found_fields:
                field_data = found_fields[field_name]
                
                # Extract value with enhanced currency handling
                if isinstance(field_data, dict):
                    value = field_data.get("value", "")
                    # Special handling for Enterprise Value / Price to extract currency
                    if field_name == "Enterprise Value / Price":
                        value = self._extract_currency_and_amount(value)
                else:
                    value = str(field_data)
                
                # Clean and normalize the value
                clean_value = self._clean_field_value(value, clean_key)
                if clean_value:
                    clean_data[clean_key] = clean_value
        
        # Add derived fields
        derived_fields = self._add_derived_fields(clean_data, final_data)
        clean_data.update(derived_fields)
        
        return clean_data
    
    def _clean_field_value(self, value: Any, field_type: str) -> str:
        """Clean and validate field values"""
        # Handle rich data structures (dict) or simple strings
        if isinstance(value, dict):
            # For dict values, extract the actual value or normalized value
            if 'normalized' in value and value['normalized']:
                extracted_value = str(value['normalized'])
            elif 'value' in value and value['value']:
                extracted_value = str(value['value'])
            else:
                extracted_value = str(value)
        elif isinstance(value, (list, tuple)):
            # For list/tuple values, join them or take first item
            extracted_value = str(value[0]) if value else ""
        else:
            # For simple string values
            extracted_value = str(value) if value is not None else ""
        
        if not extracted_value or extracted_value.strip() == "":
            return ""
        
        extracted_value = extracted_value.strip()
        
        # Special handling for different field types
        if field_type in ["closing_date"] and extracted_value:
            extracted_value = self._normalize_date(extracted_value)
        elif field_type in ["purchase_price", "payment_structure"] and extracted_value:
            extracted_value = self._normalize_currency(extracted_value)
        elif field_type in ["governing_law"] and extracted_value:
            extracted_value = self._normalize_jurisdiction(extracted_value)
        
        return extracted_value
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date strings to consistent format"""
        try:
            # Try to parse various date formats
            date_patterns = [
                "%d %B %Y",     # 1 July 2025
                "%B %d, %Y",    # July 1, 2025
                "%Y-%m-%d",     # 2025-07-01
                "%d/%m/%Y",     # 01/07/2025
                "%m/%d/%Y"      # 07/01/2025
            ]
            
            for pattern in date_patterns:
                try:
                    parsed_date = datetime.strptime(date_str, pattern)
                    return parsed_date.strftime("%B %d, %Y")  # Standard format
                except ValueError:
                    continue
            
            # If no pattern matches, return original
            return date_str
        except Exception:
            return date_str
    
    def _normalize_currency(self, currency_str: str) -> str:
        """Normalize currency strings"""
        # Handle various currency formats
        currency_str = currency_str.replace("EUR", "€").replace("USD", "$").replace("GBP", "£")
        return currency_str
    
    def _normalize_jurisdiction(self, jurisdiction_str: str) -> str:
        """Normalize jurisdiction strings"""
        jurisdiction_mappings = {
            "England and Wales": "the laws of England and Wales",
            "New York": "the laws of the State of New York",
            "Delaware": "the laws of the State of Delaware"
        }
        return jurisdiction_mappings.get(jurisdiction_str, f"the laws of {jurisdiction_str}")
    
    def _add_derived_fields(self, clean_data: Dict[str, str], final_data: Dict[str, Any]) -> Dict[str, str]:
        """Add derived fields based on extracted data"""
        derived = {}
        
        # Create full party descriptions
        if "seller_name" in clean_data and "seller_address" in clean_data:
            derived["seller_full"] = f"{clean_data['seller_name']}, located at {clean_data['seller_address']}"
        elif "seller_name" in clean_data:
            derived["seller_full"] = clean_data["seller_name"]
        
        if "buyer_name" in clean_data and "buyer_address" in clean_data:
            derived["buyer_full"] = f"{clean_data['buyer_name']}, located at {clean_data['buyer_address']}"
        elif "buyer_name" in clean_data:
            derived["buyer_full"] = clean_data["buyer_name"]
        
        # Extract completion statistics
        completion_rate = final_data.get("completion_rate", 0)
        derived["data_completion_rate"] = f"{completion_rate:.1%}"
        
        # Generate transaction summary
        if "seller_name" in clean_data and "buyer_name" in clean_data:
            derived["transaction_summary"] = f"Acquisition of {clean_data.get('target_company_name', 'target company')} by {clean_data['buyer_name']} from {clean_data['seller_name']}"
        
        return derived
    
    def apply_data_to_template(self, template_text: str, clean_data: Dict[str, str]) -> str:
        """Apply extracted data to template text by replacing placeholders"""
        result_text = template_text
        replaced_placeholders = set()  # Track what we've already replaced
        
        for field_name, value in clean_data.items():
            if value and field_name in self.placeholder_mappings:
                placeholders = self.placeholder_mappings[field_name]
                for placeholder in placeholders:
                    # Only replace if we haven't already replaced this placeholder
                    if placeholder not in replaced_placeholders and placeholder in result_text:
                        result_text = result_text.replace(placeholder, value)
                        replaced_placeholders.add(placeholder)
        
        return result_text
    
    def create_spa_context(self, final_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive context for SPA generation"""
        clean_data = self.extract_clean_data(final_data)
        
        context = {
            "extracted_data": clean_data,
            "transaction_metadata": {
                "completion_rate": final_data.get("completion_rate", 0),
                "total_fields": final_data.get("total_fields", 0),
                "found_fields_count": final_data.get("found_fields_count", 0),
                "extraction_timestamp": final_data.get("consolidation_timestamp", "")
            },
            "data_quality": self._assess_data_quality(final_data),
            "field_availability": self._create_field_availability_map(clean_data)
        }
        
        return context
    
    def _assess_data_quality(self, final_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the quality and completeness of extracted data"""
        found_fields = final_data.get("found_fields", {})
        
        # Critical fields for SPA generation
        critical_fields = ["Seller", "Buyer", "Enterprise Value / Price", "Closing Date / Longstop"]
        
        quality_assessment = {
            "has_critical_fields": all(field in found_fields for field in critical_fields),
            "critical_fields_present": [field for field in critical_fields if field in found_fields],
            "critical_fields_missing": [field for field in critical_fields if field not in found_fields],
            "confidence_scores": {
                field: data.get("confidence", 0) 
                for field, data in found_fields.items() 
                if isinstance(data, dict)
            },
            "high_confidence_fields": [
                field for field, data in found_fields.items() 
                if isinstance(data, dict) and data.get("confidence", 0) >= 0.9
            ]
        }
        
        return quality_assessment
    
    def _create_field_availability_map(self, clean_data: Dict[str, str]) -> Dict[str, bool]:
        """Create a map of which fields are available for use in templates"""
        availability_map = {}
        
        # Check availability of key fields
        key_fields = [
            "seller_name", "buyer_name", "target_company_name", "purchase_price",
            "closing_date", "governing_law", "seller_guarantor", "buyer_guarantor"
        ]
        
        for field in key_fields:
            availability_map[field] = field in clean_data and bool(clean_data[field])
        
        return availability_map
    
    def generate_data_summary(self, final_data: Dict[str, Any]) -> str:
        """Generate a human-readable summary of extracted data for logging/debugging"""
        clean_data = self.extract_clean_data(final_data)
        context = self.create_spa_context(final_data)
        
        summary_lines = [
            "=== EXTRACTED DATA SUMMARY ===",
            f"Completion Rate: {context['transaction_metadata']['completion_rate']:.1%}",
            f"Fields Found: {context['transaction_metadata']['found_fields_count']}/{context['transaction_metadata']['total_fields']}",
            "",
            "Key Transaction Details:"
        ]
        
        key_details = [
            ("Seller", clean_data.get("seller_name", "Not specified")),
            ("Buyer", clean_data.get("buyer_name", "Not specified")),
            ("Target Company", clean_data.get("target_company_name", "Not specified")),
            ("Purchase Price", clean_data.get("purchase_price", "Not specified")),
            ("Closing Date", clean_data.get("closing_date", "Not specified")),
            ("Governing Law", clean_data.get("governing_law", "Not specified"))
        ]
        
        for label, value in key_details:
            summary_lines.append(f"  {label}: {value}")
        
        summary_lines.extend([
            "",
            f"High Confidence Fields: {len(context['data_quality']['high_confidence_fields'])}",
            f"Critical Fields Present: {', '.join(context['data_quality']['critical_fields_present'])}",
            "================================"
        ])
        
        return "\n".join(summary_lines) 

    def _extract_currency_and_amount(self, value: Any) -> str:
        """Extract currency and amount from Enterprise Value / Price field"""
        if not value:
            return ""
        
        value_str = str(value)
        
        # Look for currency patterns in the text
        currency_patterns = {
            r'(\$[\d,]+(?:\.\d{2})?)': 'USD',
            r'(€[\d,]+(?:\.\d{2})?)': 'EUR', 
            r'(£[\d,]+(?:\.\d{2})?)': 'GBP',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP|€|\$|£))': 'DETECTED',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:million|billion|thousand))': 'WITH_UNIT'
        }
        
        # Check if there's already currency information
        for pattern, currency_type in currency_patterns.items():
            import re
            match = re.search(pattern, value_str, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # If no currency found, try to infer from context
        # Look for currency indicators in the surrounding text
        if 'euro' in value_str.lower() or 'eur' in value_str.lower():
            return f"€{value_str}"
        elif 'dollar' in value_str.lower() or 'usd' in value_str.lower():
            return f"${value_str}"
        elif 'pound' in value_str.lower() or 'gbp' in value_str.lower():
            return f"£{value_str}"
        
        # Default to USD if no currency found (you can change this default)
        return f"${value_str}" 