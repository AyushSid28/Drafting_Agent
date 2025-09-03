#!/usr/bin/env python3
"""
Add 5 SPA sheets to existing clause library using exact 16-column structure.
Each article file will contain clauses from all SPAs (existing + new).
"""

import pandas as pd
import json
import os
from typing import Dict, List, Any

class SPALibraryAdder:
    def __init__(self, excel_path: str, output_folder: str = "clause_library_jsons"):
        self.excel_path = excel_path
        self.output_folder = output_folder
        self.issues_log: List[str] = []
        
        # Exact same mapping as original ClauseLibraryAgent
        self.mapping = {
            "Clause ID": "clause_id",
            "SPA Source": "spa_source", 
            "Article #": "article",
            "Clause #": "clause",
            "Full Text": "full_text",
            "Category": "category",
            "Sub-Category": "sub_category",
            "Jurisdiction": "jurisdiction",
            "Keywords": "keywords",
            "Tags": "tags",
            "Definitions Used": "definitions_used",
            "Related Clauses": "related_clauses",
            "Cross-Refs Inline?": "cross_refs_inline",
            "Notes": "notes",
            "Hierarchy Depth": "hierarchy_depth",
            "Clause Family Name": "clause_family_name"
        }
        
        self.required_fields = ["clause_id", "spa_source", "article", "clause", "full_text"]

    def map_article_to_existing_structure(self, article_name: str) -> str:
        """
        Map new SPA article names to existing article structure.
        """
        if not article_name or pd.isna(article_name) or article_name.strip() == "":
            return "[MISSING DATA]"
        
        article_name = str(article_name).strip()
        
        # Map Roman numerals to numbers
        roman_to_number = {
            "I": "1", "II": "2", "III": "3", "IV": "4", 
            "V": "5", "VI": "6", "VII": "7", "VIII": "8",
            "IX": "9", "X": "10", "XI": "11", "XII": "12"
        }
        
        if article_name in roman_to_number:
            return roman_to_number[article_name]
        
        # Map special articles
        if article_name == "Intro":
            return "Intro"
        elif article_name == "Recitals":
            return "Intro"  # Map to existing Intro
        elif article_name == "A":
            return "A"
        elif article_name == "Schedule 1":
            return "Schedule_1"
        elif article_name == "Sched 2":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "Sched 3":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "Sched 5":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "Sched 6":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "Sched 7":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "Sched 8":
            return "Schedule_1"  # Map to existing Schedule_1
        elif article_name == "ExA":
            return "A"  # Map to existing A
        elif article_name == "Article #":
            return "[MISSING DATA]"
        
        # Handle sub-articles like "1.2", "1.3" - map to main article
        if "." in article_name:
            main_article = article_name.split(".")[0]
            if main_article.isdigit():
                return main_article
        
        # Keep as is for numbered articles that match existing structure
        if article_name.isdigit() and int(article_name) <= 18:
            return article_name
        
        # Default to missing data for unknown articles
        return "[MISSING DATA]"

    def validate_and_process_row(self, row: pd.Series, sheet_name: str) -> Dict[str, Any]:
        """
        Process row with mapping to existing article structure
        """
        processed = {}
        
        # Process each field using exact same mapping
        for excel_col, json_key in self.mapping.items():
            # Convert to string and handle NaN values
            raw_value = row.get(excel_col, "")
            if pd.isna(raw_value):
                value = ""
            else:
                value = str(raw_value).strip()
            
            # Guardrail: flag missing required fields
            if json_key in self.required_fields and not value:
                self.issues_log.append(f"[MISSING DATA] {json_key} missing in row {row.name+2}")
                value = "[MISSING DATA]"
            
            # Guardrail: normalize boolean fields
            if json_key == "cross_refs_inline":
                value = str(value).strip().lower() in ["yes", "true", "1"]
            
            # Guardrail: split keywords/tags/definitions/related_clauses if comma-separated
            if json_key in ["keywords", "tags", "definitions_used", "related_clauses"]:
                value = [v.strip() for v in value.split(",") if v.strip()] if value else []
            
            processed[json_key] = value
        
        # Map article to existing structure
        original_article = processed.get("article", "")
        mapped_article = self.map_article_to_existing_structure(original_article)
        processed["article"] = mapped_article
        
        return processed

    def group_by_article(self, processed_rows: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Group by mapped article names
        """
        grouped = {}
        for row in processed_rows:
            article = row.get("article", "Unknown_Article").strip()
            if not article:
                article = "Unknown_Article"
            if article not in grouped:
                grouped[article] = []
            grouped[article].append(row)
        return grouped

    def load_existing_articles(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load all existing article JSON files
        """
        existing_articles = {}
        
        if not os.path.exists(self.output_folder):
            return existing_articles
            
        for filename in os.listdir(self.output_folder):
            if filename.startswith("article_") and filename.endswith(".json"):
                filepath = os.path.join(self.output_folder, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        existing_articles[filename] = json.load(f)
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
                    
        return existing_articles

    def add_spas_to_library(self, sheet_names: List[str]):
        """
        Process multiple SPA sheets and add to existing library
        """
        print(f"Processing {len(sheet_names)} SPA sheets...")
        
        # Load existing articles
        existing_articles = self.load_existing_articles()
        print(f"Loaded {len(existing_articles)} existing article files")
        
        # Process each sheet
        for sheet_name in sheet_names:
            print(f"\nProcessing sheet: {sheet_name}")
            
            try:
                # Read Excel sheet
                df = pd.read_excel(self.excel_path, sheet_name=sheet_name)
                print(f"  - Found {len(df)} rows")
                
                # Process rows
                processed_rows = []
                for idx, row in df.iterrows():
                    processed = self.validate_and_process_row(row, sheet_name)
                    processed_rows.append(processed)
                
                # Group by mapped article
                grouped = self.group_by_article(processed_rows)
                print(f"  - Grouped into {len(grouped)} mapped articles")
                
                # Add to existing articles
                for article, clauses in grouped.items():
                    # Create safe filename for mapped article
                    safe_article = article.replace("/", "_").replace(" ", "_").replace(".", "_")
                    filename = f"article_{safe_article}.json"
                    
                    # Only add to existing files
                    if filename in existing_articles:
                        existing_articles[filename].extend(clauses)
                        print(f"  - Added {len(clauses)} clauses to {filename}")
                    else:
                        print(f"  - WARNING: {filename} not found in existing structure, skipping")
                        self.issues_log.append(f"Article {article} from {sheet_name} not mapped to existing structure")
                    
            except Exception as e:
                print(f"Error processing sheet {sheet_name}: {e}")
                self.issues_log.append(f"Error processing sheet {sheet_name}: {e}")
        
        # Write updated files
        print(f"\nWriting updated article files...")
        for filename, clauses in existing_articles.items():
            filepath = os.path.join(self.output_folder, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(clauses, f, ensure_ascii=False, indent=2)
            print(f"  - Updated {filename} with {len(clauses)} total clauses")
        
        # Write issues log
        if self.issues_log:
            log_path = os.path.join(self.output_folder, "issues_log.txt")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"\n--- Processing {len(sheet_names)} new SPAs ---\n")
                for issue in self.issues_log:
                    f.write(issue + "\n")
            print(f"Issues logged to: {log_path}")

def main():
    excel_file = "/Users/ayushsiddhant/Desktop/CLAUSE LIBRARY.xlsx"
    output_folder = "clause_library_jsons"
    
    # Target sheets to process - ALL 5 SPAs
    sheet_names = [
        "DAX Partners",
        "SteriCycle", 
        "SENIOR PREFERRED SPA",
        "AIGSCPA",
        "Enterra Energy Corp."
    ]
    
    adder = SPALibraryAdder(
        excel_path=excel_file,
        output_folder=output_folder
    )
    
    adder.add_spas_to_library(sheet_names)
    print(f"\n✅ Successfully added {len(sheet_names)} SPAs to clause library!")

if __name__ == "__main__":
    main() 