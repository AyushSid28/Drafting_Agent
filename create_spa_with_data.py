"""
Create SPA with actual extracted data - bypassing LLM to test data population
"""

import json
import sys
import os
import re
from datetime import datetime
sys.path.append(os.path.dirname(__file__))

from services.data_mapping_service import DataMappingService

def create_spa_with_extracted_data(final_data_file: str) -> str:
    """Create a comprehensive SPA using actual extracted data from the JSON file"""
    
    # Load the JSON file
    try:
        with open(final_data_file, 'r', encoding='utf-8') as f:
            final_data = json.load(f)
        print(f"✅ Loaded JSON file: {final_data_file}")
    except Exception as e:
        print(f"❌ Error loading JSON: {e}")
        return ""
    
    # Extract clean data using DataMappingService
    data_mapper = DataMappingService()
    clean_data = data_mapper.extract_clean_data(final_data)
    
    print(f"📊 Extracted {len(clean_data)} data fields")
    
    # Create a comprehensive SPA template with all the extracted data
    spa_content = f"""# STOCK PURCHASE AGREEMENT

**Date:** {datetime.now().strftime('%B %d, %Y')}

**Parties:** {clean_data.get('buyer_name', '[BUYER]')} (the "**Buyer**") and {clean_data.get('seller_name', '[SELLER]')} (the "**Seller**")

**Purchase Price:** {clean_data.get('payment_structure', clean_data.get('purchase_price', '[PURCHASE_PRICE]'))}

---

## ARTICLE 1 - DEFINITIONS AND INTERPRETATION

*Note: This section incorporates best practices from multiple similar agreements.*

### 1.1 **Definitions**

In this Share Purchase Agreement ("**Agreement**"), unless the context requires otherwise, the following terms shall have the meanings ascribed to them below:

**1.1.1 "Agreement"** means this Share Purchase Agreement between {clean_data.get('seller_name', '[SELLER]')} and {clean_data.get('buyer_name', '[BUYER]')}, including all schedules and annexes attached hereto.

**1.1.2 "Buyer"** shall refer to {clean_data.get('buyer_name', '[BUYER]')}, a legal entity duly organized and existing under the laws of {clean_data.get('governing_law', '[JURISDICTION]')}, with its registered office located at {clean_data.get('buyer_address', '[BUYER_ADDRESS]')}.

**1.1.3 "Seller"** shall refer to {clean_data.get('seller_name', '[SELLER]')}, a legal entity duly organized and existing under the laws of {clean_data.get('governing_law', '[JURISDICTION]')}, with its registered office located at {clean_data.get('seller_address', '[SELLER_ADDRESS]')}.

**1.1.4 "Target Company"** shall refer to {clean_data.get('target_company_name', '[TARGET]')}, a company incorporated under the laws of {clean_data.get('governing_law', '[JURISDICTION]')}.

**1.1.5 "Purchase Price"** shall mean the total consideration of {clean_data.get('payment_structure', clean_data.get('purchase_price', '[PURCHASE_PRICE]'))} to be paid by the Buyer to the Seller for the acquisition of all the issued and outstanding shares of the Target Company.

**1.1.6 "Closing Date"** shall refer to {clean_data.get('closing_date', '[CLOSING_DATE]')} or such other date as agreed upon by the Parties in writing.

**1.1.7 "Guarantors"** shall collectively refer to {clean_data.get('seller_guarantor', '[SELLER_GUARANTOR]')} (Seller's Guarantor) and {clean_data.get('buyer_guarantor', '[BUYER_GUARANTOR]')} (Buyer's Guarantor).

**1.1.8 "Governing Law"** shall refer to {clean_data.get('governing_law', '[JURISDICTION]')}.

**1.1.9 "Material Contracts"** shall refer to {clean_data.get('material_contracts', '[MATERIAL_CONTRACTS]')}.

**1.1.10 "Regulatory Approvals"** shall refer to {clean_data.get('regulatory_approvals', '[REGULATORY_APPROVALS]')}.

---

## ARTICLE 2 - PURCHASE AND SALE

*Note: This section incorporates best practices from multiple similar agreements.*

### 2.1 **Purchase and Sale of Shares**

Subject to the terms and conditions of this Agreement, the Seller agrees to sell, transfer, assign, and deliver to the Buyer, and the Buyer agrees to purchase and accept from the Seller, all of the issued and outstanding shares of {clean_data.get('target_company_name', '[TARGET]')} (the "**Shares**").

### 2.2 **Purchase Price and Payment**

The total consideration for the Shares shall be {clean_data.get('payment_structure', clean_data.get('purchase_price', '[PURCHASE_PRICE]'))}, payable as follows:

(a) **Payment Structure:** {clean_data.get('payment_structure', '[PAYMENT_STRUCTURE]')}

(b) **Price Adjustments:** {clean_data.get('price_adjustments', '[PRICE_ADJUSTMENTS]')}

### 2.3 **Closing**

The completion of the transactions contemplated herein (the "**Closing**") shall take place on {clean_data.get('closing_date', '[CLOSING_DATE]')} at such location as agreed upon by the Parties.

---

## ARTICLE 3 - CONDITIONS PRECEDENT

### 3.1 **Regulatory Approvals**

The completion of this Agreement is subject to obtaining the following regulatory approvals: {clean_data.get('regulatory_approvals', '[REGULATORY_APPROVALS]')}.

---

## ARTICLE 4 - REPRESENTATIONS AND WARRANTIES

### 4.1 **Seller's Representations**

The Seller represents and warrants to the Buyer that {clean_data.get('seller_name', '[SELLER]')} is a legal entity duly organized and existing under {clean_data.get('governing_law', '[JURISDICTION]')}.

### 4.2 **Target Company Representations**

The Seller represents and warrants that {clean_data.get('target_company_name', '[TARGET]')} is duly incorporated and validly existing under {clean_data.get('governing_law', '[JURISDICTION]')}.

---

## ARTICLE 5 - GUARANTEES

### 5.1 **Seller's Guarantor**

{clean_data.get('seller_guarantor', '[SELLER_GUARANTOR]')} hereby guarantees the performance of all obligations of the Seller under this Agreement.

### 5.2 **Buyer's Guarantor**

{clean_data.get('buyer_guarantor', '[BUYER_GUARANTOR]')} hereby guarantees the performance of all obligations of the Buyer under this Agreement.

---

## ARTICLE 6 - INDEMNIFICATION

### 6.1 **Indemnification Provisions**

{clean_data.get('indemnification', '[INDEMNIFICATION]')}

---

## ARTICLE 7 - MATERIAL CONTRACTS

### 7.1 **Included Material Contracts**

The Target Company is party to the following material contracts: {clean_data.get('material_contracts', '[MATERIAL_CONTRACTS]')}.

---

## ARTICLE 8 - GOVERNING LAW

### 8.1 **Governing Law**

This Agreement shall be governed by and construed in accordance with {clean_data.get('governing_law', '[JURISDICTION]')}.

---

## SIGNATURES

**IN WITNESS WHEREOF**, the parties have executed this Stock Purchase Agreement as of the date first written above.

**BUYER:**
{clean_data.get('buyer_name', '[BUYER]')}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER:**
{clean_data.get('seller_name', '[SELLER]')}

By: _________________________
Name: _______________________
Title: ______________________

**TARGET COMPANY:**
{clean_data.get('target_company_name', '[TARGET]')}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER'S GUARANTOR:**
{clean_data.get('seller_guarantor', '[SELLER_GUARANTOR]')}

By: _________________________
Name: _______________________
Title: ______________________

**BUYER'S GUARANTOR:**
{clean_data.get('buyer_guarantor', '[BUYER_GUARANTOR]')}

By: _________________________
Name: _______________________
Title: ______________________
"""

    # Apply final placeholder replacement to catch any missed ones
    from optimized_spa_generator import forceful_party_placeholder_replacement
    
    buyer_name = clean_data.get("buyer_name", "")
    seller_name = clean_data.get("seller_name", "")
    target_company = clean_data.get("target_company_name", "")
    
    spa_content = forceful_party_placeholder_replacement(
        spa_content,
        buyer_name,
        seller_name,
        target_company,
        clean_data
    )
    
    return spa_content

def test_spa_creation():
    """Test creating SPA with actual extracted data"""
    print("=== Testing SPA Creation with Extracted Data ===")
    
    json_file = "final_data/final_input_53d2399c-ddfb-4291-a730-0eefd62ea5ed_20250728_191634.json"
    
    spa_content = create_spa_with_extracted_data(json_file)
    
    if spa_content:
        # Save the generated SPA
        output_file = "test_generated_spa_with_data.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(spa_content)
        
        print(f"✅ Generated SPA saved to: {output_file}")
        print(f"📄 SPA length: {len(spa_content)} characters")
        
        # Check for remaining placeholders
        placeholders = re.findall(r'\[[A-Z_]+\]', spa_content)
        if placeholders:
            print(f"⚠️ Remaining placeholders: {set(placeholders)}")
        else:
            print(f"🎉 No placeholders found - all data successfully populated!")
        
        # Show first part of the generated SPA
        print(f"\n📋 First 800 characters of generated SPA:")
        print("-" * 60)
        print(spa_content[:800])
        print("-" * 60)
        
        return spa_content
    else:
        print("❌ Failed to generate SPA")
        return None

if __name__ == "__main__":
    test_spa_creation() 