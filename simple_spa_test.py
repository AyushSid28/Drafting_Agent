import json
import os
import sys
from typing import Dict, Any

# Add the drafting directory to the path
sys.path.append(os.path.dirname(__file__))

from services.data_mapping_service import DataMappingService

def test_spa_with_final_data(final_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simple test function to generate SPA from any final_data input
    
    Args:
        final_data: Dictionary containing extracted and consolidated data
        
    Returns:
        Dictionary with test results including cleaned data and validation
    """
    try:
        print("=== SPA Generation Test ===")
        print(f"Input data keys: {list(final_data.keys())}")
        
        # Initialize data mapper
        data_mapper = DataMappingService()
        
        # Extract clean data
        print("\n1. Extracting clean data...")
        cleaned_data = data_mapper.extract_clean_data(final_data)
        print(f"Cleaned data keys: {list(cleaned_data.keys())}")
        
        # Show sample of cleaned data
        print("\n2. Sample cleaned data:")
        for key, value in list(cleaned_data.items())[:10]:  # Show first 10 items
            if value and value != "[UNKNOWN]":
                print(f"  {key}: {value}")
        
        # Validate data structure
        print("\n3. Validating data structure...")
        required_keys = ['found_fields', 'extracted_fields', 'consolidated_data']
        missing_keys = [key for key in required_keys if key not in final_data]
        
        if missing_keys:
            print(f"  WARNING: Missing keys: {missing_keys}")
        else:
            print("  ✓ All required keys present")
        
        # Check for found_fields
        found_fields = final_data.get('found_fields', {})
        if found_fields:
            print(f"  ✓ Found {len(found_fields)} fields in found_fields")
        else:
            print("  WARNING: No found_fields data")
        
        # Generate sample SPA content
        print("\n4. Generating sample SPA content...")
        spa_content = generate_sample_spa(cleaned_data)
        
        return {
            "success": True,
            "cleaned_data": cleaned_data,
            "found_fields_count": len(found_fields),
            "missing_keys": missing_keys,
            "spa_content": spa_content,
            "validation_passed": len(missing_keys) == 0
        }
        
    except Exception as e:
        print(f"ERROR: {e}")
        return {
            "success": False,
            "error": str(e),
            "cleaned_data": {},
            "spa_content": None
        }

def generate_sample_spa(cleaned_data: Dict[str, Any]) -> str:
    """
    Generate a sample SPA content using cleaned data
    """
    spa_lines = []
    spa_lines.append("STOCK PURCHASE AGREEMENT")
    spa_lines.append("=" * 50)
    spa_lines.append("")
    
    # Add extracted data
    spa_lines.append("EXTRACTED TRANSACTION DATA:")
    spa_lines.append("-" * 30)
    
    # Map common fields to SPA sections
    field_mappings = {
        'seller_name': 'Seller',
        'buyer_name': 'Buyer', 
        'target_company': 'Target Company',
        'purchase_price': 'Purchase Price',
        'closing_date': 'Closing Date',
        'jurisdiction': 'Jurisdiction',
        'transaction_type': 'Transaction Type'
    }
    
    for field_key, display_name in field_mappings.items():
        value = cleaned_data.get(field_key)
        if value and value != "[UNKNOWN]":
            spa_lines.append(f"{display_name}: {value}")
    
    # Add any other non-empty fields
    for key, value in cleaned_data.items():
        if key not in field_mappings and value and value != "[UNKNOWN]":
            spa_lines.append(f"{key.replace('_', ' ').title()}: {value}")
    
    spa_lines.append("")
    spa_lines.append("SAMPLE SPA SECTIONS:")
    spa_lines.append("-" * 30)
    
    # Generate sample sections based on available data
    if cleaned_data.get('seller_name'):
        spa_lines.append("\n1. DEFINITIONS")
        spa_lines.append(f"1.1 'Seller' means {cleaned_data['seller_name']}")
    
    if cleaned_data.get('buyer_name'):
        spa_lines.append(f"1.2 'Buyer' means {cleaned_data['buyer_name']}")
    
    if cleaned_data.get('target_company'):
        spa_lines.append(f"1.3 'Target' means {cleaned_data['target_company']}")
    
    if cleaned_data.get('purchase_price'):
        spa_lines.append(f"\n2. PURCHASE AND SALE")
        spa_lines.append(f"2.1 Purchase Price: {cleaned_data['purchase_price']}")
    
    return "\n".join(spa_lines)

def test_with_json_file(file_path: str) -> Dict[str, Any]:
    """
    Test with data from a JSON file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            final_data = json.load(f)
        
        print(f"Testing with file: {file_path}")
        return test_spa_with_final_data(final_data)
        
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return {"success": False, "error": f"File not found: {file_path}"}
    except json.JSONDecodeError:
        print(f"Invalid JSON in file: {file_path}")
        return {"success": False, "error": f"Invalid JSON in file: {file_path}"}

def test_with_sample_data():
    """
    Test with sample data
    """
    sample_data = {
        "found_fields": {
            "seller_name": "ABC Corporation",
            "buyer_name": "XYZ Holdings Ltd", 
            "target_company": "Target Corp",
            "purchase_price": "$10,000,000",
            "closing_date": "December 31, 2025"
        },
        "extracted_fields": {
            "seller": "ABC Corporation",
            "buyer": "XYZ Holdings Ltd",
            "target": "Target Corp",
            "price": "$10,000,000",
            "date": "December 31, 2025"
        },
        "consolidated_data": {
            "transaction_type": "Share Purchase",
            "jurisdiction": "Delaware"
        }
    }
    
    print("Testing with sample data...")
    return test_spa_with_final_data(sample_data)

if __name__ == "__main__":
    # Test with sample data
    result = test_with_sample_data()
    
    print(f"\n=== FINAL RESULT ===")
    print(f"Success: {result['success']}")
    if result['success']:
        print(f"Validation passed: {result['validation_passed']}")
        print(f"Found fields count: {result['found_fields_count']}")
        print(f"Cleaned data keys: {list(result['cleaned_data'].keys())}")
        
        print(f"\n=== SPA CONTENT ===")
        print(result['spa_content'])
    else:
        print(f"Error: {result['error']}")
    
    # Test with actual file if available
    final_data_dir = os.path.join(os.path.dirname(__file__), "final_data")
    if os.path.exists(final_data_dir):
        json_files = [f for f in os.listdir(final_data_dir) if f.endswith('.json')]
        if json_files:
            latest_file = max(json_files, key=lambda x: os.path.getmtime(os.path.join(final_data_dir, x)))
            file_path = os.path.join(final_data_dir, latest_file)
            print(f"\n=== Testing with latest file: {latest_file} ===")
            test_with_json_file(file_path) 