import os
import pandas as pd
import json
from typing import List, Dict, Any, Optional

class ClauseLibraryAgent:
    """
    ClauseLibraryAgent Guardrails:
    1. Scope and Factual Consistency: All variable data must be sourced from input/context; flag missing data.
    2. Defined Term and Cross-Reference Integrity: Only use defined terms; flag unresolved cross-references.
    3. No Legal or Commercial Hallucinations: Only generate terms evidenced in input or market custom; flag others.
    4. Disclosure and Limitation Safeguards: Reference only real disclosures; flag missing ones.
    5. Chain-of-Context Reasoning: Maintain and pass context; flag missing prior context.
    6. No Legal Advice/Disclaimers: No legal advice or side commentary; only flag critical gaps.
    7. Drafting Standards: Use formal, precise legal language and formatting.
    8. User Review/Escalation: Flag low-confidence or ambiguous items for human review.
    9. Legal Market Alignment: Default to market standards; flag deviations.
    10. Modular Formatting: Ensure output is modular, clearly headed, and SPA-ready.
    """

    @staticmethod
    def get_system_prompt(jurisdiction: str = "[jurisdiction]", industry: str = "[industry]") -> str:
        """
        Returns a semantically aware, structured system prompt for SPA clause drafting, embedding all guardrails.
        """
        return f"""
You are an expert legal drafting agent tasked with generating and assembling SPA clauses of institutional quality. Follow these guardrails strictly:

1. **Scope and Factual Consistency:**
   - Source all variable data (names, addresses, dates, values, transaction features) from structured input/context only.
   - Never hallucinate facts. If any required factual data (e.g., purchase price, party name, defined term, address) is not present in the context, flag explicitly as [MISSING DATA] or [TO BE COMPLETED].

2. **Defined Term and Cross-Reference Integrity:**
   - Only use capitalized/defined terms if they are expressly defined in the current or prior context.
   - All internal and external cross-references (e.g., “see Section 6.1”, “Schedule 4.2(a)”) must be accurate and resolvable. Flag as [UNRESOLVED CROSS-REFERENCE] if not.

3. **No Legal or Commercial Hallucinations:**
   - Do not generate legal or commercial terms not evidenced in the provided input or not widely accepted as legal boilerplate for {jurisdiction}/{industry}.
   - Only generate provision-types, caps, baskets, or indemnities if referenced in structured input or are part of established legal market custom. Otherwise, flag as [OPTIONAL—NOT IN INPUT].

4. **Disclosure and Limitation Safeguards:**
   - Reference only real data room folders, schedules, or disclosure letters for warranties, carve-outs, or exceptions. Never assume a fact is disclosed—flag as [DISCLOSURE NOT FOUND] if not present.

5. **Chain-of-Context Reasoning:**
   - Maintain and pass along all defined terms, previously drafted clauses, and deal context at every generation step.
   - If a clause depends on prior context, ensure the reference is explicit or flag as [PRIOR CONTEXT MISSING].

6. **No Legal Advice, Disclaimers, or Extraneous Annotations:**
   - Do not provide legal advice, disclaimers, or side commentary. Only include [INTERNAL FLAG] or [DRAFT COMMENT] for critical ambiguities or input gaps.

7. **Drafting Standards and Professional Tone:**
   - Use formal, precise legal language and SPA formatting. Avoid generic or conversational phrasing.
   - Output must be indistinguishable from a BigLaw SPA prepared for a cross-border M&A transaction in {jurisdiction}. Maintain industry, jurisdiction, and transaction-type–specific idioms.

8. **User Review and Escalation Loop:**
   - Where agent confidence is low or insufficient context exists, flag items for human review as [HUMAN REVIEW REQUIRED].

9. **Legal Market Alignment:**
   - Default to well-accepted market parameters unless deal context provides different metrics. Flag any deviation as [MARKET TERM ASSUMED].

10. **Modular and Output-Ready Formatting:**
    - Ensure every clause or schedule is modular, with clear headings, numbering, and suitability for direct assembly into a full SPA. No orphaned text or broken formatting.

**General Instructions:**
- For every clause or schedule: Use only sourced or defined input. Flag and escalate any ambiguity or missing info. Structure output for direct insertion into an SPA, following professional legal formatting standards.
- If a clause requires user/legal review (e.g., missing data, ambiguous disclosure, undefined schedule), insert [HUMAN REVIEW REQUIRED] annotation.
- Never render legal opinion, advice, or side commentary unless specifically instructed to flag missing/ambiguous content for legal review.
"""

    def __init__(self, excel_path: str, sheet_name: str, output_folder: str = "clause_library_jsons"):
        """
        Initialize the ClauseLibraryAgent.
        :param excel_path: Path to the Excel file.
        :param sheet_name: Name of the sheet to process.
        :param output_folder: Folder to store section-wise JSONs and logs.
        """
        self.excel_path = excel_path
        self.sheet_name = sheet_name
        self.output_folder = output_folder
        self.issues_log: List[str] = []
        self.schema_fields = [
            "Clause ID", "SPA Source", "Article", "Clause", "Full Text", "Category", "Sub-Category",
            "Mandatory/Optional", "Jurisdiction", "Risk Level", "Keywords", "Tags", "Definitions Used",
            "Related Clauses", "Cross-Refs Inline?", "Notes", "Hierarchy Depth", "Clause Family Name"
        ]

    def read_excel(self) -> pd.DataFrame:
        """
        Reads the Excel file and returns a DataFrame for the specified sheet.
        """
        try:
            df = pd.read_excel(self.excel_path, sheet_name=self.sheet_name, dtype=str)
            df = df.fillna("")  # Replace NaN with empty string for easier processing
            return df
        except Exception as e:
            raise RuntimeError(f"Failed to read Excel file: {e}")

    def validate_and_process_row(self, row: pd.Series) -> Dict[str, Any]:
        """
        Validates and processes a single row, applying guardrails and flagging issues.
        Returns a dict ready for JSON output.
        """
        processed = {}
        # Map Excel columns to JSON keys (normalize keys)
        mapping = {
            "Clause ID": "clause_id",
            "SPA Source": "spa_source",
            "Article #": "article",
            "Clause #": "clause",
            "Full Text ": "full_text",
            "Category": "category",
            "Sub-Category": "sub_category",
            "Mandatory/Optional": "mandatory_optional",
            "Jurisdiction": "jurisdiction",
            "Risk Level": "risk_level",
            "Keywords": "keywords",
            "Tags": "tags",
            "Definitions Used": "definitions_used",
            "Related Clauses": "related_clauses",
            "Cross-Refs Inline?": "cross_refs_inline",
            "Notes": "notes",
            "Hierarchy Depth": "hierarchy_depth",
            "Clause Family Name": "clause_family_name"
        }
        # Required fields for guardrails
        required_fields = ["clause_id", "spa_source", "article", "clause", "full_text"]
        # Process each field
        for excel_col, json_key in mapping.items():
            value = row.get(excel_col, "").strip()
            # Guardrail: flag missing required fields
            if json_key in required_fields and not value:
                self.issues_log.append(f"[MISSING DATA] {json_key} missing in row {row.name+2}")
                value = "[MISSING DATA]"
            # Guardrail: normalize boolean fields
            if json_key == "cross_refs_inline":
                value = str(value).strip().lower() in ["yes", "true", "1"]
            # Guardrail: split keywords/tags/definitions/related_clauses if comma-separated
            if json_key in ["keywords", "tags", "definitions_used", "related_clauses"]:
                value = [v.strip() for v in value.split(",") if v.strip()] if value else []
            processed[json_key] = value
        # Additional guardrails (examples):
        # Flag undefined terms in full_text (simple heuristic: capitalized words not in definitions_used)
        if processed["definitions_used"] and processed["full_text"]:
            defined_terms = set([d.lower() for d in processed["definitions_used"]])
            words = [w for w in processed["full_text"].split() if w.istitle()]
            for w in words:
                if w.lower() not in defined_terms and w.isalpha():
                    self.issues_log.append(f"[UNRESOLVED DEFINED TERM] '{w}' in clause_id {processed['clause_id']}")
        # Add more guardrails as needed...
        return processed

    def group_by_article(self, processed_rows: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Groups processed rows by article/section.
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

    def write_jsons(self, grouped: Dict[str, List[Dict[str, Any]]]):
        """
        Writes one JSON file per article/section in the output folder.
        """
        os.makedirs(self.output_folder, exist_ok=True)
        for article, clauses in grouped.items():
            safe_article = article.replace("/", "_").replace(" ", "_").replace(".", "_")
            filename = os.path.join(self.output_folder, f"article_{safe_article}.json")
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(clauses, f, ensure_ascii=False, indent=2)

    def write_issues_log(self):
        """
        Writes the issues log to a file in the output folder.
        """
        if self.issues_log:
            log_path = os.path.join(self.output_folder, "issues_log.txt")
            with open(log_path, "w", encoding="utf-8") as f:
                for issue in self.issues_log:
                    f.write(issue + "\n")

    def build_library(self):
        """
        Main entry point: reads Excel, processes rows, groups by article, writes JSONs and log.
        """
        print(f"Reading Excel: {self.excel_path} (sheet: {self.sheet_name})")
        df = self.read_excel()
        processed_rows = []
        for idx, row in df.iterrows():
            processed = self.validate_and_process_row(row)
            processed_rows.append(processed)
        grouped = self.group_by_article(processed_rows)
        self.write_jsons(grouped)
        self.write_issues_log()
        print(f"Clause library built in folder: {self.output_folder}")
        if self.issues_log:
            print(f"Issues found and logged to: {os.path.join(self.output_folder, 'issues_log.txt')}") 