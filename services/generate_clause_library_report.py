#!/usr/bin/env python3
"""
Generate a comprehensive report of the clause library for senior dev review.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any

class ClauseLibraryReporter:
    """
    Generates comprehensive reports for the clause library.
    """
    
    def __init__(self, json_folder: str = "clause_library_jsons"):
        self.json_folder = json_folder
        self.report_data = {}
    
    def analyze_library(self) -> Dict[str, Any]:
        """Analyze the entire clause library and return statistics."""
        analysis = {
            'total_files': 0,
            'total_clauses': 0,
            'articles': {},
            'categories': {},
            'jurisdictions': {},
            'mandatory_vs_optional': {},
            'risk_levels': {},
            'sample_clauses': []
        }
        
        if not os.path.exists(self.json_folder):
            return analysis
        
        json_files = [f for f in os.listdir(self.json_folder) if f.endswith('.json')]
        analysis['total_files'] = len(json_files)
        
        for filename in json_files:
            filepath = os.path.join(self.json_folder, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                clauses = json.load(f)
                
            analysis['total_clauses'] += len(clauses)
            
            # Analyze each clause
            for clause in clauses:
                # Article analysis
                article = clause.get('article', 'Unknown')
                analysis['articles'][article] = analysis['articles'].get(article, 0) + 1
                
                # Category analysis
                category = clause.get('category', 'Unknown')
                analysis['categories'][category] = analysis['categories'].get(category, 0) + 1
                
                # Jurisdiction analysis
                jurisdiction = clause.get('jurisdiction', 'Unknown')
                analysis['jurisdictions'][jurisdiction] = analysis['jurisdictions'].get(jurisdiction, 0) + 1
                
                # Mandatory vs Optional
                mandatory = clause.get('mandatory_optional', 'Unknown')
                analysis['mandatory_vs_optional'][mandatory] = analysis['mandatory_vs_optional'].get(mandatory, 0) + 1
                
                # Risk levels
                risk = clause.get('risk_level', 'Unknown')
                analysis['risk_levels'][risk] = analysis['risk_levels'].get(risk, 0) + 1
                
                # Sample clauses (first 5 from each file)
                if len(analysis['sample_clauses']) < 20:
                    analysis['sample_clauses'].append({
                        'file': filename,
                        'clause_id': clause.get('clause_id', ''),
                        'article': clause.get('article', ''),
                        'clause': clause.get('clause', ''),
                        'category': clause.get('category', ''),
                        'full_text': clause.get('full_text', '')[:200] + '...' if len(clause.get('full_text', '')) > 200 else clause.get('full_text', '')
                    })
        
        return analysis
    
    def generate_text_report(self) -> str:
        """Generate a comprehensive text report."""
        analysis = self.analyze_library()
        
        report = f"""
{'='*80}
CLAUSE LIBRARY ANALYSIS REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}

📊 OVERVIEW
{'='*80}
• Total JSON Files: {analysis['total_files']}
• Total Clauses: {analysis['total_clauses']}
• Average Clauses per File: {analysis['total_clauses']/analysis['total_files']:.1f} (if files > 0)

📋 ARTICLES BREAKDOWN
{'='*80}"""
        
        for article, count in sorted(analysis['articles'].items(), key=lambda x: x[1], reverse=True):
            report += f"\n• {article}: {count} clauses"
        
        report += f"""

📂 CATEGORIES BREAKDOWN
{'='*80}"""
        
        for category, count in sorted(analysis['categories'].items(), key=lambda x: x[1], reverse=True):
            report += f"\n• {category}: {count} clauses"
        
        report += f"""

🌍 JURISDICTIONS
{'='*80}"""
        
        for jurisdiction, count in sorted(analysis['jurisdictions'].items(), key=lambda x: x[1], reverse=True):
            report += f"\n• {jurisdiction}: {count} clauses"
        
        report += f"""

⚖️ MANDATORY VS OPTIONAL
{'='*80}"""
        
        for mandatory, count in sorted(analysis['mandatory_vs_optional'].items(), key=lambda x: x[1], reverse=True):
            report += f"\n• {mandatory}: {count} clauses"
        
        report += f"""

⚠️ RISK LEVELS
{'='*80}"""
        
        for risk, count in sorted(analysis['risk_levels'].items(), key=lambda x: x[1], reverse=True):
            report += f"\n• Risk Level {risk}: {count} clauses"
        
        report += f"""

📝 SAMPLE CLAUSES
{'='*80}"""
        
        for i, sample in enumerate(analysis['sample_clauses'][:10], 1):
            report += f"""

Sample {i}:
• File: {sample['file']}
• Clause ID: {sample['clause_id']}
• Article: {sample['article']}
• Clause: {sample['clause']}
• Category: {sample['category']}
• Text: {sample['full_text']}
"""
        
        report += f"""

📁 FILES LIST
{'='*80}"""
        
        if os.path.exists(self.json_folder):
            files = sorted([f for f in os.listdir(self.json_folder) if f.endswith('.json')])
            for file in files:
                filepath = os.path.join(self.json_folder, file)
                size = os.path.getsize(filepath)
                report += f"\n• {file} ({size:,} bytes)"
        
        report += f"""

{'='*80}
END OF REPORT
{'='*80}
"""
        
        return report
    
    def save_report(self, output_file: str = "clause_library_report.txt"):
        """Save the report to a file."""
        report = self.generate_text_report()
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"✅ Report saved to: {output_file}")
    
    def print_report(self):
        """Print the report to console."""
        report = self.generate_text_report()
        print(report)

def main():
    """Main function to generate and display the report."""
    reporter = ClauseLibraryReporter()
    reporter.print_report()
    reporter.save_report()

if __name__ == "__main__":
    main() 