import pandas as pd
import json
import os
from typing import Dict, List, Any

class NewSPAProcessor:
    def __init__(self):
        self.issues_log = []
        # Define the 16-column mapping for the new SPAs (exact same as existing)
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
        self.clause_library_dir = "clause_library_jsons"
        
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
                self.issues_log.append(f"Missing required field {json_key} in row")
            
            processed[json_key] = value
        
        # Map article to existing structure
        if 'article' in processed:
            processed['article'] = self.map_article_to_existing_structure(processed['article'])
        
        # Set spa_source to sheet name
        processed['spa_source'] = sheet_name
        
        return processed
    
    def group_by_article(self, processed_rows: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group processed rows by article"""
        grouped = {}
        
        for row in processed_rows:
            article = row.get('article', 'Unknown_Article')
            if article == '':
                article = 'Unknown_Article'
            
            if article not in grouped:
                grouped[article] = []
            grouped[article].append(row)
        
        return grouped
    
    def load_existing_articles(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load all existing article JSON files"""
        existing_articles = {}
        
        if not os.path.exists(self.clause_library_dir):
            print(f"❌ Clause library directory not found: {self.clause_library_dir}")
            return existing_articles
        
        for filename in os.listdir(self.clause_library_dir):
            if filename.startswith('article_') and filename.endswith('.json'):
                filepath = os.path.join(self.clause_library_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        existing_articles[filename] = data
                except Exception as e:
                    print(f"❌ Error loading {filename}: {e}")
        
        return existing_articles
    
    def add_new_spas_to_library(self, sheet_names: List[str]):
        """Add new SPAs to the existing clause library"""
        excel_file = "/Users/ayushsiddhant/Desktop/CLAUSE LIBRARY (5).xlsx"
        
        if not os.path.exists(excel_file):
            print(f"❌ Excel file not found: {excel_file}")
            return
        
        # Load existing articles
        existing_articles = self.load_existing_articles()
        print(f"📚 Loaded {len(existing_articles)} existing article files")
        
        issues = []
        
        for sheet_name in sheet_names:
            print(f"\n🔄 Processing: {sheet_name}")
            
            try:
                # Read the sheet
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                print(f"   📊 Found {len(df)} clauses")
                
                # Process each row
                processed_rows = []
                for idx, row in df.iterrows():
                    try:
                        processed_row = self.validate_and_process_row(row, sheet_name)
                        processed_rows.append(processed_row)
                    except Exception as e:
                        issues.append(f"Error processing row {idx} in {sheet_name}: {e}")
                
                # Group by article
                grouped_articles = self.group_by_article(processed_rows)
                print(f"   📁 Grouped into {len(grouped_articles)} articles")
                
                # Merge with existing articles
                for article, clauses in grouped_articles.items():
                    filename = f"article_{article}.json"
                    
                    if filename in existing_articles:
                        # Extend existing article
                        existing_articles[filename].extend(clauses)
                        print(f"   ✅ Added {len(clauses)} clauses to {filename}")
                    else:
                        issues.append(f"Article {article} from {sheet_name} not found in existing structure")
                        print(f"   ⚠️ Article {article} not found in existing structure")
                
            except Exception as e:
                issues.append(f"Error processing {sheet_name}: {e}")
                print(f"   ❌ Error processing {sheet_name}: {e}")
        
        # Write updated articles back to files
        print(f"\n💾 Writing updated articles...")
        for filename, clauses in existing_articles.items():
            filepath = os.path.join(self.clause_library_dir, filename)
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(clauses, f, indent=2, ensure_ascii=False)
                print(f"   ✅ Updated {filename} with {len(clauses)} clauses")
            except Exception as e:
                issues.append(f"Error writing {filename}: {e}")
                print(f"   ❌ Error writing {filename}: {e}")
        
        # Log issues
        if issues:
            with open(os.path.join(self.clause_library_dir, "issues_log.txt"), "a", encoding="utf-8") as f:
                f.write(f"\n--- New SPA Processing Issues ---\n")
                for issue in issues:
                    f.write(f"{issue}\n")
            print(f"\n⚠️ {len(issues)} issues logged to issues_log.txt")
        
        print(f"\n🎉 Successfully processed {len(sheet_names)} SPAs!")

if __name__ == "__main__":
    processor = NewSPAProcessor()
    
    # Target SPAs to add
    target_spas = [
        "15Kadmon Holdings, Inc",
        "12PLAYTIKA UK-HOUSE OF FUN LIMI", 
        "18Celcuity Inc",
        "19B4MC Gold Mines, Inc",
        "20INCONTACT, INC."
    ]
    
    processor.add_new_spas_to_library(target_spas) 