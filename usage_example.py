"""
Usage Example for SPA Generation Test Function

This file demonstrates how to use the test_spa_with_final_data function
to test SPA generation with any final_data input.
"""

import json
import os
from simple_spa_test import test_spa_with_final_data, test_with_json_file

def example_1_basic_usage():
    """
    Example 1: Basic usage with sample data
    """
    print("=== Example 1: Basic Usage ===")
    
    # Sample final_data structure
    final_data = {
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
    
    # Test the function
    result = test_spa_with_final_data(final_data)
    
    print(f"Result: {result['success']}")
    if result['success']:
        print(f"Cleaned data keys: {list(result['cleaned_data'].keys())}")
        print(f"SPA Content preview:")
        print(result['spa_content'][:300] + "...")

def example_2_with_json_file():
    """
    Example 2: Using data from a JSON file
    """
    print("\n=== Example 2: Using JSON File ===")
    
    # Test with a specific file
    file_path = "final_data/final_input_a3285f4f-f041-418e-9be0-542e6269b7f5_20250728_180005.json"
    
    if os.path.exists(file_path):
        result = test_with_json_file(file_path)
        print(f"Result: {result['success']}")
        if result['success']:
            print(f"Found {result['found_fields_count']} fields")
            print(f"Cleaned data keys: {list(result['cleaned_data'].keys())}")
    else:
        print(f"File not found: {file_path}")

def example_3_custom_data():
    """
    Example 3: Using custom data structure
    """
    print("\n=== Example 3: Custom Data Structure ===")
    
    # Custom final_data with different structure
    custom_data = {
        "found_fields": {
            "seller_name": "TechStart Inc",
            "buyer_name": "GlobalTech Corp",
            "purchase_price": "$5,000,000",
            "closing_date": "March 15, 2025",
            "jurisdiction": "California"
        },
        "extracted_fields": {
            "seller": "TechStart Inc",
            "buyer": "GlobalTech Corp",
            "price": "$5,000,000"
        },
        "consolidated_data": {
            "transaction_type": "Asset Purchase",
            "payment_terms": "50% at closing, 50% in 6 months"
        }
    }
    
    result = test_spa_with_final_data(custom_data)
    print(f"Result: {result['success']}")
    if result['success']:
        print(f"Validation passed: {result['validation_passed']}")
        print(f"SPA Content preview:")
        print(result['spa_content'][:400] + "...")

def example_4_error_handling():
    """
    Example 4: Testing error handling with invalid data
    """
    print("\n=== Example 4: Error Handling ===")
    
    # Invalid data structure
    invalid_data = {
        "found_fields": {},  # Empty found_fields
        "extracted_fields": {},
        # Missing consolidated_data
    }
    
    result = test_spa_with_final_data(invalid_data)
    print(f"Result: {result['success']}")
    print(f"Missing keys: {result.get('missing_keys', [])}")

def example_5_batch_testing():
    """
    Example 5: Batch testing multiple files
    """
    print("\n=== Example 5: Batch Testing ===")
    
    final_data_dir = "final_data"
    if os.path.exists(final_data_dir):
        json_files = [f for f in os.listdir(final_data_dir) if f.endswith('.json')]
        
        print(f"Found {len(json_files)} JSON files to test:")
        for i, filename in enumerate(json_files[:3], 1):  # Test first 3 files
            file_path = os.path.join(final_data_dir, filename)
            print(f"\n{i}. Testing {filename}...")
            
            result = test_with_json_file(file_path)
            if result['success']:
                print(f"   ✓ Success - {result['found_fields_count']} fields found")
            else:
                print(f"   ✗ Failed - {result.get('error', 'Unknown error')}")

def main():
    """
    Run all examples
    """
    print("SPA Generation Test Function - Usage Examples")
    print("=" * 50)
    
    # Run all examples
    example_1_basic_usage()
    example_2_with_json_file()
    example_3_custom_data()
    example_4_error_handling()
    example_5_batch_testing()
    
    print("\n" + "=" * 50)
    print("USAGE SUMMARY:")
    print("1. Use test_spa_with_final_data(final_data) to test any data structure")
    print("2. Use test_with_json_file(file_path) to test with JSON files")
    print("3. The function returns a dictionary with success status and results")
    print("4. Check 'cleaned_data' for mapped fields and 'spa_content' for sample output")

if __name__ == "__main__":
    main() 