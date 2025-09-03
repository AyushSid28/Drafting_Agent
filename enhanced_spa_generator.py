"""
Enhanced SPA Generator that ensures all extracted data is properly populated
"""

import json
import os
import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple

from services.data_mapping_service import DataMappingService
from optimized_spa_generator import OptimizedSPAGenerator, forceful_party_placeholder_replacement

class EnhancedSPAGenerator(OptimizedSPAGenerator):
    """Enhanced SPA Generator that ensures comprehensive data population"""
    
    def __init__(self):
        super().__init__()
        self.data_mapper = DataMappingService()
    
    def generate_spa_with_comprehensive_data_population(
        self, 
        final_data: Dict[str, Any], 
        session_id: str, 
        loi_content: Optional[str] = None
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Generate SPA with comprehensive data population ensuring all extracted data is used
        """
        print("🚀 Starting Enhanced SPA Generation with Comprehensive Data Population")
        
        # Extract and clean data using DataMappingService
        clean_data = self.data_mapper.extract_clean_data(final_data)
        print(f"📊 Extracted {len(clean_data)} clean data fields")
        
        # Create comprehensive SPA context
        spa_context = self.data_mapper.create_spa_context(final_data)
        
        # Generate LOI content if not provided
        if not loi_content:
            loi_content = self._create_loi_content_from_data(final_data)
        
        # Create enhanced metadata
        metadata = {
            "generation_date": datetime.now().isoformat(),
            "session_id": session_id,
            "data_completion_rate": final_data.get("completion_rate", 0),
            "total_fields_extracted": len(clean_data),
            "data_quality": spa_context["data_quality"],
            "field_availability": spa_context["field_availability"]
        }
        
        # Generate comprehensive SPA content
        spa_content = self._generate_comprehensive_spa_content(clean_data, metadata)
        
        # Apply multiple rounds of placeholder replacement to ensure complete population
        spa_content = self._apply_comprehensive_placeholder_replacement(spa_content, clean_data)
        
        # Final validation
        remaining_placeholders = re.findall(r'\[[A-Z_]+\]', spa_content)
        if remaining_placeholders:
            print(f"⚠️ Warning: {len(remaining_placeholders)} placeholders remain: {set(remaining_placeholders)}")
        else:
            print(f"🎉 Success: All placeholders replaced with actual data!")
        
        # Save the enhanced SPA
        file_paths = self._save_enhanced_spa(spa_content, metadata, session_id)
        
        return spa_content, {**metadata, "file_paths": file_paths}
    
    def _create_loi_content_from_data(self, final_data: Dict[str, Any]) -> str:
        """Create LOI content from extracted data"""
        found_fields = final_data.get("found_fields", {})
        loi_parts = []
        
        for field_name, field_data in found_fields.items():
            if isinstance(field_data, dict) and "value" in field_data:
                value = field_data["value"]
                if value and value != "[UNKNOWN]":
                    loi_parts.append(f"{field_name}: {value}")
        
        return "\n".join(loi_parts)
    
    def _generate_comprehensive_spa_content(self, clean_data: Dict[str, str], metadata: Dict[str, Any]) -> str:
        """Generate comprehensive SPA content with all extracted data"""
        
        # Extract key fields with fallbacks
        buyer_name = clean_data.get('buyer_name', '[BUYER]')
        seller_name = clean_data.get('seller_name', '[SELLER]')
        target_company = clean_data.get('target_company_name', '[TARGET]')
        purchase_price = clean_data.get('payment_structure', clean_data.get('purchase_price', '[PURCHASE_PRICE]'))
        closing_date = clean_data.get('closing_date', '[CLOSING_DATE]')
        governing_law = clean_data.get('governing_law', '[JURISDICTION]')
        seller_guarantor = clean_data.get('seller_guarantor', '[SELLER_GUARANTOR]')
        buyer_guarantor = clean_data.get('buyer_guarantor', '[BUYER_GUARANTOR]')
        seller_address = clean_data.get('seller_address', '[SELLER_ADDRESS]')
        buyer_address = clean_data.get('buyer_address', '[BUYER_ADDRESS]')
        material_contracts = clean_data.get('material_contracts', '[MATERIAL_CONTRACTS]')
        regulatory_approvals = clean_data.get('regulatory_approvals', '[REGULATORY_APPROVALS]')
        indemnification = clean_data.get('indemnification', '[INDEMNIFICATION]')
        price_adjustments = clean_data.get('price_adjustments', '[PRICE_ADJUSTMENTS]')
        
        spa_content = f"""# STOCK PURCHASE AGREEMENT

**Date:** {datetime.now().strftime('%B %d, %Y')}

**Parties:** {buyer_name} (the "Buyer") and {seller_name} (the "Seller")

**Purchase Price:** {purchase_price}

---

## ARTICLE 1 - DEFINITIONS AND INTERPRETATION

*Note: This section incorporates best practices from {metadata.get('total_fields_extracted', 0)} extracted data fields.*

### 1.1 **Definitions**

In this Share Purchase Agreement ("Agreement"), unless the context requires otherwise, the following terms shall have the meanings ascribed to them below:

**1.1.1 "Agreement"** means this Share Purchase Agreement between {seller_name} and {buyer_name}, including all schedules and annexes attached hereto.

**1.1.2 "Buyer"** shall refer to {buyer_name}, as identified in the extracted transaction data.

**1.1.3 "Seller"** shall refer to {seller_name}, as identified in the extracted transaction data.

**1.1.4 "Target Company"** shall refer to {target_company}, a company incorporated under {governing_law}.

**1.1.5 "Purchase Price"** shall mean the total consideration of {purchase_price} to be paid by the Buyer to the Seller for the acquisition of all the issued and outstanding shares of the Target Company.

**1.1.6 "Closing Date"** shall refer to {closing_date} or such other date as agreed upon by the Parties in writing.

**1.1.7 "Guarantors"** shall collectively refer to {seller_guarantor} (Seller's Guarantor) and {buyer_guarantor} (Buyer's Guarantor).

**1.1.8 "Governing Law"** shall refer to {governing_law}.

**1.1.9 "Material Contracts"** shall refer to {material_contracts}.

**1.1.10 "Regulatory Approvals"** shall refer to {regulatory_approvals}.

---

## ARTICLE 2 - PURCHASE AND SALE

*Note: This section incorporates best practices from multiple similar agreements.*

### 2.1 **Purchase and Sale of Shares**

Subject to the terms and conditions of this Agreement, the Seller agrees to sell, transfer, assign, and deliver to the Buyer, and the Buyer agrees to purchase and accept from the Seller, all of the issued and outstanding shares of {target_company} (the "Shares").

### 2.2 **Purchase Price and Payment**

The total consideration for the Shares shall be {purchase_price}, payable as follows:

(a) **Payment Structure:** {purchase_price}

(b) **Price Adjustments:** {price_adjustments}

### 2.3 **Closing**

The completion of the transactions contemplated herein (the "Closing") shall take place on {closing_date} at such location as agreed upon by the Parties.

---

## ARTICLE 3 - CONDITIONS PRECEDENT

### 3.1 **Regulatory Approvals**

The completion of this Agreement is subject to obtaining the following regulatory approvals: {regulatory_approvals}.

---

## ARTICLE 4 - REPRESENTATIONS AND WARRANTIES

### 4.1 **Seller's Representations**

The Seller represents and warrants to the Buyer that {seller_name} is a legal entity duly organized and existing under {governing_law}.

### 4.2 **Target Company Representations**

The Seller represents and warrants that {target_company} is duly incorporated and validly existing under {governing_law}.

---

## ARTICLE 5 - GUARANTEES

### 5.1 **Seller's Guarantor**

{seller_guarantor} hereby guarantees the performance of all obligations of the Seller under this Agreement.

### 5.2 **Buyer's Guarantor**

{buyer_guarantor} hereby guarantees the performance of all obligations of the Buyer under this Agreement.

---

## ARTICLE 6 - INDEMNIFICATION

### 6.1 **Indemnification Provisions**

{indemnification}

---

## ARTICLE 7 - MATERIAL CONTRACTS

### 7.1 **Included Material Contracts**

The Target Company is party to the following material contracts: {material_contracts}.

---

## ARTICLE 8 - GOVERNING LAW

### 8.1 **Governing Law**

This Agreement shall be governed by and construed in accordance with {governing_law}.

---

## SIGNATURES

**IN WITNESS WHEREOF**, the parties have executed this Stock Purchase Agreement as of the date first written above.

**BUYER:**
{buyer_name}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER:**
{seller_name}

By: _________________________
Name: _______________________
Title: ______________________

**TARGET COMPANY:**
{target_company}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER'S GUARANTOR:**
{seller_guarantor}

By: _________________________
Name: _______________________
Title: ______________________

**BUYER'S GUARANTOR:**
{buyer_guarantor}

By: _________________________
Name: _______________________
Title: ______________________
"""
        
        return spa_content
    
    def _apply_comprehensive_placeholder_replacement(self, content: str, clean_data: Dict[str, str]) -> str:
        """Apply comprehensive placeholder replacement with multiple passes"""
        
        # Extract key values for replacement
        buyer_name = clean_data.get("buyer_name", "")
        seller_name = clean_data.get("seller_name", "")
        target_company = clean_data.get("target_company_name", "")
        
        # Apply multiple rounds of replacement
        for round_num in range(3):  # Multiple passes to catch all variations
            content = forceful_party_placeholder_replacement(
                content, buyer_name, seller_name, target_company, clean_data
            )
            
            # Apply additional specific replacements
            replacements = [
                ('[BUYER]', buyer_name),
                ('[SELLER]', seller_name),
                ('[TARGET]', target_company),
                ('[TARGET_COMPANY]', target_company),
                ('[PURCHASE_PRICE]', clean_data.get('payment_structure', clean_data.get('purchase_price', ''))),
                ('[CLOSING_DATE]', clean_data.get('closing_date', '')),
                ('[JURISDICTION]', clean_data.get('governing_law', '')),
                ('[SELLER_GUARANTOR]', clean_data.get('seller_guarantor', '')),
                ('[BUYER_GUARANTOR]', clean_data.get('buyer_guarantor', '')),
                ('[SELLER_ADDRESS]', clean_data.get('seller_address', '')),
                ('[BUYER_ADDRESS]', clean_data.get('buyer_address', '')),
                ('[MATERIAL_CONTRACTS]', clean_data.get('material_contracts', '')),
                ('[REGULATORY_APPROVALS]', clean_data.get('regulatory_approvals', '')),
                ('[INDEMNIFICATION]', clean_data.get('indemnification', '')),
                ('[PRICE_ADJUSTMENTS]', clean_data.get('price_adjustments', ''))
            ]
            
            for placeholder, replacement in replacements:
                if replacement:  # Only replace if we have a value
                    content = content.replace(placeholder, replacement)
        
        return content
    
    def _save_enhanced_spa(self, content: str, metadata: Dict[str, Any], session_id: str) -> Dict[str, str]:
        """Save enhanced SPA with proper file management"""
        
        from pathlib import Path
        
        # Create output directory
        output_dir = Path("generated_spas") / session_id
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save markdown file
        spa_file_md = output_dir / f"SPA_{session_id}.md"
        with open(spa_file_md, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Save plain text version
        plain_text = re.sub(r'[#*_`]', '', content)
        spa_file_txt = output_dir / f"SPA_{session_id}.txt"
        with open(spa_file_txt, 'w', encoding='utf-8') as f:
            f.write(plain_text)
        
        # Save metadata
        metadata_file = output_dir / f"metadata_{session_id}.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)
        
        return {
            "spa_markdown_path": str(spa_file_md),
            "spa_text_path": str(spa_file_txt),
            "metadata_path": str(metadata_file)
        }

# Function that can be used in main.py
def generate_enhanced_spa_from_final_data(final_data: Dict[str, Any], session_id: str) -> Tuple[str, Dict[str, Any]]:
    """
    Main function to generate enhanced SPA from final_data
    This can be called from main.py to ensure all data is properly populated
    """
    generator = EnhancedSPAGenerator()
    return generator.generate_spa_with_comprehensive_data_population(final_data, session_id) 