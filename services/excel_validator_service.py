#!/usr/bin/env python3
"""
Excel Validator Service - Checks Excel files for sheets, columns, and data quality.
"""

import os
import pandas as pd
from typing import Dict, List, Any, Optional

class ExcelValidatorService:
    """
    Service to validate Excel files for clause library processing.
    """
    
    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.validation_results = {}
    
    def check_file_exists(self) -> bool:
        """Check if the Excel file exists."""
        exists = os.path.exists(self.excel_path)
        self.validation_results['file_exists'] = exists
        return exists
    
    def get_sheet_names(self) -> List[str]:
        """Get all sheet names from the Excel file."""
        try:
            xl = pd.ExcelFile(self.excel_path)
            sheet_names = xl.sheet_names
            self.validation_results['sheet_names'] = sheet_names
            return sheet_names
        except Exception as e:
            self.validation_results['sheet_error'] = str(e)
            return []
    
    def get_columns_for_sheet(self, sheet_name: str) -> Dict[str, Any]:
        """Get column information for a specific sheet."""
        try:
            df = pd.read_excel(self.excel_path, sheet_name=sheet_name)
            columns_info = {
                'columns': list(df.columns),
                'total_rows': len(df),
                'non_empty_rows': len(df.dropna(how='all')),
                'sample_data': df.head(3).to_dict('records')
            }
            self.validation_results[f'columns_{sheet_name}'] = columns_info
            return columns_info
        except Exception as e:
            return {'error': str(e)}
    
    def validate_schema_compatibility(self, sheet_name: str, expected_columns: List[str]) -> Dict[str, Any]:
        """Check if the sheet has the expected columns for clause library processing."""
        columns_info = self.get_columns_for_sheet(sheet_name)
        if 'error' in columns_info:
            return columns_info
        
        actual_columns = columns_info['columns']
        missing_columns = [col for col in expected_columns if col not in actual_columns]
        extra_columns = [col for col in actual_columns if col not in expected_columns]
        
        compatibility = {
            'has_all_required': len(missing_columns) == 0,
            'missing_columns': missing_columns,
            'extra_columns': extra_columns,
            'total_columns': len(actual_columns),
            'expected_columns': expected_columns,
            'actual_columns': actual_columns
        }
        
        self.validation_results[f'compatibility_{sheet_name}'] = compatibility
        return compatibility
    
    def comprehensive_validation(self, sheet_name: str) -> Dict[str, Any]:
        """Run comprehensive validation on a sheet."""
        expected_columns = [
            "Clause ID", "SPA Source", "Article #", "Clause #", "Full Text ",
            "Category", "Sub-Category", "Mandatory/Optional", "Jurisdiction",
            "Risk Level", "Keywords", "Tags", "Definitions Used", "Related Clauses",
            "Cross-Refs Inline?", "Notes", "Hierarchy Depth", "Clause Family Name"
        ]
        
        validation = {
            'file_exists': self.check_file_exists(),
            'sheet_names': self.get_sheet_names(),
            'target_sheet_exists': sheet_name in self.get_sheet_names(),
            'columns_info': self.get_columns_for_sheet(sheet_name),
            'schema_compatibility': self.validate_schema_compatibility(sheet_name, expected_columns)
        }
        
        return validation
    
    def print_validation_report(self, sheet_name: str):
        """Print a comprehensive validation report."""
        validation = self.comprehensive_validation(sheet_name)
        
        print("=" * 60)
        print("📊 EXCEL VALIDATION REPORT")
        print("=" * 60)
        
        # File status
        print(f"📁 File: {self.excel_path}")
        print(f"✅ File exists: {validation['file_exists']}")
        
        # Sheet information
        print(f"\n📋 Available sheets ({len(validation['sheet_names'])}):")
        for i, sheet in enumerate(validation['sheet_names'], 1):
            marker = "🎯" if sheet == sheet_name else "  "
            print(f"   {marker} {i}. '{sheet}'")
        
        # Target sheet status
        target_exists = validation['target_sheet_exists']
        print(f"\n🎯 Target sheet '{sheet_name}': {'✅ FOUND' if target_exists else '❌ NOT FOUND'}")
        
        if target_exists:
            # Column information
            cols_info = validation['columns_info']
            print(f"\n📊 Sheet '{sheet_name}' details:")
            print(f"   📄 Total rows: {cols_info['total_rows']}")
            print(f"   📝 Non-empty rows: {cols_info['non_empty_rows']}")
            print(f"   📋 Columns found: {len(cols_info['columns'])}")
            
            # Schema compatibility
            compat = validation['schema_compatibility']
            print(f"\n🔍 Schema compatibility:")
            print(f"   ✅ Has all required columns: {compat['has_all_required']}")
            
            if compat['missing_columns']:
                print(f"   ❌ Missing columns: {compat['missing_columns']}")
            
            if compat['extra_columns']:
                print(f"   ℹ️  Extra columns: {compat['extra_columns']}")
            
            # Sample data
            print(f"\n📋 Sample data (first 3 rows):")
            for i, row in enumerate(cols_info['sample_data'], 1):
                print(f"   Row {i}: {list(row.keys())[:3]}...")  # Show first 3 columns
        
        print("=" * 60)

def main():
    """Main function to run validation."""
    excel_file = "/Users/ayushsiddhant/Desktop/CLAUSE LIBRARY.xlsx"
    sheet_name = "mBalance Holding B.V"
    
    validator = ExcelValidatorService(excel_file)
    validator.print_validation_report(sheet_name)

if __name__ == "__main__":
    main() 