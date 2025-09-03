#!/usr/bin/env python3
"""
Standalone script to build clause library from Excel file.
This script processes the CLAUSE LIBRARY.xlsx file and generates section-wise JSON files.
"""

import os
import sys
from pathlib import Path

# Add the drafting directory to the path so we can import the agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.clause_library_agent import ClauseLibraryAgent

def main():
    """
    Main function to run the clause library builder.
    """
    # File paths - adjust these as needed
    excel_file = "/Users/ayushsiddhant/Desktop/CLAUSE LIBRARY.xlsx"
    sheet_name = "mBalance Holding B.V"
    output_folder = "clause_library_jsons"
    
    # Check if Excel file exists
    if not os.path.exists(excel_file):
        print(f"❌ Error: Excel file '{excel_file}' not found!")
        print(f"Please make sure the file is in the current directory: {os.getcwd()}")
        return
    
    print(f"📁 Excel file found: {excel_file}")
    print(f"📋 Sheet to process: {sheet_name}")
    print(f"📂 Output folder: {output_folder}")
    print("-" * 50)
    
    try:
        # Initialize and run the agent
        agent = ClauseLibraryAgent(
            excel_path=excel_file,
            sheet_name=sheet_name,
            output_folder=output_folder
        )
        
        print("🚀 Starting clause library build...")
        agent.build_library()
        
        print("-" * 50)
        print("✅ Clause library build completed successfully!")
        print(f"📁 JSON files created in: {output_folder}/")
        
        # List the created files
        if os.path.exists(output_folder):
            files = os.listdir(output_folder)
            json_files = [f for f in files if f.endswith('.json')]
            if json_files:
                print(f"📄 Created {len(json_files)} JSON files:")
                for file in sorted(json_files):
                    print(f"   - {file}")
            
            # Check for issues log
            if os.path.exists(os.path.join(output_folder, "issues_log.txt")):
                print("⚠️  Issues found - check issues_log.txt for details")
        
    except Exception as e:
        print(f"❌ Error during clause library build: {e}")
        return

if __name__ == "__main__":
    main() 