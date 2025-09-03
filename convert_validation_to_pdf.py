#!/usr/bin/env python3
"""
Simple wrapper to convert any validation results JSON to PDF
Usage: python3 convert_validation_to_pdf.py [json_file_path]
"""

import sys
import os
from json_to_pdf_converter import ValidationResultsPDFConverter

def main():
    """Convert validation results JSON to PDF"""
    
    # Get JSON file path from command line or use default
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
    else:
        # Use the most recent validation results file
        validation_dir = "validation_results"
        json_files = [f for f in os.listdir(validation_dir) if f.endswith('.json') and 'all_documents' in f]
        
        if not json_files:
            print("❌ No validation results JSON files found in validation_results/")
            return
        
        # Get the most recent file
        json_files.sort(reverse=True)
        json_file = os.path.join(validation_dir, json_files[0])
        print(f"📄 Using most recent validation results: {json_file}")
    
    # Check if file exists
    if not os.path.exists(json_file):
        print(f"❌ JSON file not found: {json_file}")
        return
    
    # Generate output PDF path
    base_name = os.path.splitext(os.path.basename(json_file))[0]
    pdf_file = os.path.join(os.path.dirname(json_file), f"{base_name}.pdf")
    
    print(f"🔄 Converting {json_file} to PDF...")
    
    # Create converter and generate PDF
    converter = ValidationResultsPDFConverter(json_file)
    success = converter.generate_pdf(pdf_file)
    
    if success:
        print(f"✅ PDF generated successfully!")
        print(f"📁 File: {pdf_file}")
        print(f"📏 Size: {os.path.getsize(pdf_file)} bytes")
        print(f"🔗 Full path: {os.path.abspath(pdf_file)}")
    else:
        print("❌ Failed to generate PDF report")

if __name__ == "__main__":
    main() 