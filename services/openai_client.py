"""
OpenAI Client Integration - OpenAI API operations

This module handles all OpenAI API operations for document processing and analysis.
"""

import logging
import os
from typing import Dict, Any, List, Optional
from openai import AsyncOpenAI
from config import config
import json

class OpenAIClient:
    """OpenAI client for document processing operations"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize OpenAI client"""
        self.logger = logging.getLogger("OpenAIClient")
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        self._setup_client()
    
    def _setup_client(self):
        """Setup OpenAI client"""
        try:
            if self.api_key:
                self.client = AsyncOpenAI(api_key=self.api_key)
                self.logger.info("OpenAI client initialized successfully")
            else:
                self.logger.warning("OpenAI API key not found")
                self.client = None
        except Exception as e:
            self.logger.error(f"Failed to initialize OpenAI client: {e}")
            self.client = None

    def _parse_json(self, raw: str) -> Dict[str, Any]:
        """Robust JSON parser that strips code fences and extracts the first JSON object/array."""
        try:
            # Fast path
            return json.loads(raw)
        except Exception:
            pass
        try:
            # Strip markdown code fences if present
            txt = raw.strip()
            if txt.startswith("```"):
                # remove first fence line
                lines = txt.splitlines()
                # drop first line and any trailing fence
                if lines and lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                txt = "\n".join(lines).strip()
            # Try loading again
            return json.loads(txt)
        except Exception:
            pass
        try:
            # Fallback: find first JSON object/array in text
            start_obj = raw.find('{')
            start_arr = raw.find('[')
            start = min(x for x in [start_obj, start_arr] if x != -1) if (start_obj != -1 or start_arr != -1) else -1
            if start >= 0:
                candidate = raw[start:]
                # attempt incremental truncation from the end to find parsable JSON
                for end in range(len(candidate), max(len(candidate) - 5000, 0), -1):
                    try:
                        return json.loads(candidate[:end])
                    except Exception:
                        continue
        except Exception:
            pass
        # Give up; return raw
        return {"raw": raw, "error": "json_parse_failed"}
    
    def is_available(self) -> bool:
        """Check if OpenAI client is available"""
        return self.client is not None
    
    async def classify_document(self, content: str) -> Dict[str, Any]:
        """Classify document type using OpenAI"""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"document_type": "unknown", "confidence": 0.0, "reasoning": ["Client not available"]}
        
        try:
            prompt = f"""
            Analyze the following legal document content and classify it into one of these types:
            - securities_offering_term_sheet
            - term_sheet
            - contract
            - litigation
            - patent
            - regulatory_filing
            - merger_acquisition
            - loan_agreement
            - prospectus
            - asset_backed_securities
            - credit_card_trust
            - unknown
            
            Document content:
            {content[:2000]}...
            
            Return only the classification type and confidence score (0-1).
            Format: type|confidence|reasoning
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            parts = result.split('|')
            
            if len(parts) >= 2:
                doc_type_str = parts[0].strip()
                confidence = float(parts[1].strip())
                reasoning = parts[2].strip() if len(parts) > 2 else ""
                
                return {
                    "document_type": doc_type_str,
                    "confidence": confidence,
                    "reasoning": [reasoning] if reasoning else []
                }
            
            return {
                "document_type": "unknown",
                "confidence": 0.0,
                "reasoning": ["Classification failed"]
            }
            
        except Exception as e:
            self.logger.error(f"Error classifying document: {e}")
            return {
                "document_type": "unknown",
                "confidence": 0.0,
                "reasoning": [f"Classification error: {str(e)}"]
            }
    
    async def generate_enhanced_annotation(self, content: str, filename: str) -> Dict[str, Any]:
        """Generate comprehensive annotation using OpenAI"""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        
        try:
            prompt = f"""
            Analyze the following legal document and create a comprehensive annotation.
            
            Document: {filename}
            Content: {content[:3000]}...
            
            Create a detailed annotation with the following structure:
            1. Document classification (type, confidence, reasoning)
            2. Transaction overview (issuer, type, offerings, dates, size)
            3. Key parties involved
            4. Securities terms and conditions
            5. Important dates and deadlines
            6. Pricing terms and financial details
            7. Offering structure and mechanics
            8. Regulatory information and compliance
            9. Financial metrics and ratios
            10. Quality assessment and completeness
            
            Return the annotation as a structured JSON object.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.1
            )
            
            # Parse response and return annotation
            annotation_text = response.choices[0].message.content.strip()
            
            # For now, return a basic structure - in practice you'd parse the JSON response
            return {
                "source_file": filename,
                "processed_at": "2025-07-01T00:00:00",
                "annotation_text": annotation_text,
                "annotation_method": "openai_gpt4"
            }
            
        except Exception as e:
            self.logger.error(f"Error generating enhanced annotation: {e}")
            return {
                "source_file": filename,
                "processed_at": "2025-07-01T00:00:00",
                "error": str(e),
                "annotation_method": "fallback"
            }
    
    async def evaluate_quality(self, agent_name: str, output: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate quality of agent output using OpenAI"""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"passed": False, "quality_score": 0.0, "failed_checks": ["Client not available"]}
        
        try:
            prompt = f"""
            Evaluate the quality of {agent_name} agent output:
            
            Output: {str(output)[:1000]}...
            
            Evaluate based on:
            1. Completeness (0-1)
            2. Accuracy (0-1)
            3. Relevance (0-1)
            4. Consistency (0-1)
            
            Return: passed|quality_score|failed_checks|recommendations
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            parts = result.split('|')
            
            if len(parts) >= 2:
                passed = parts[0].strip().lower() == "true"
                quality_score = float(parts[1].strip())
                failed_checks = parts[2].strip().split(',') if len(parts) > 2 else []
                recommendations = parts[3].strip().split(',') if len(parts) > 3 else []
                
                return {
                    "passed": passed,
                    "quality_score": quality_score,
                    "failed_checks": failed_checks,
                    "recommendations": recommendations
                }
            
            return {
                "passed": False,
                "quality_score": 0.0,
                "failed_checks": ["Evaluation failed"],
                "recommendations": []
            }
            
        except Exception as e:
            self.logger.error(f"Error evaluating quality: {e}")
            return {
                "passed": False,
                "quality_score": 0.0,
                "failed_checks": [f"Evaluation error: {str(e)}"],
                "recommendations": []
            } 

    async def analyze_document(self, document_text: str, analysis_type: str, custom_prompt: str = None) -> Dict[str, Any]:
        """Analyze document for various purposes using OpenAI GPT-3.5 only. Accepts optional custom_prompt for compatibility."""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Use custom prompt if provided, otherwise use default
            if custom_prompt:
                prompt = custom_prompt
            else:
                # Optional truncation via config; 0 means no truncation
                max_chars = config.MAX_DOC_CHARS_ANALYZER
                doc_preview = document_text if not max_chars else document_text[:max_chars]
                prompt = f"""
                You are an expert legal document analyst. Perform the following analysis type: {analysis_type}.
                Document:
                {doc_preview}...
                Return your analysis as a structured JSON object, with clear fields relevant to {analysis_type}.
                """
            
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.1
            )
            analysis_text = response.choices[0].message.content.strip()
            return {"analysis": analysis_text, "analysis_type": analysis_type}
        except Exception as e:
            self.logger.error(f"Error analyzing document: {e}")
            return {"error": str(e), "analysis_type": analysis_type}

    async def extract_document_information(self, document_text: str, document_type: str) -> Dict[str, Any]:
        """Extract structured information from a document using OpenAI GPT-4o-mini.
        This supports multiple document-type-specific schemas, including 'term_sheet_financing'.
        """
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Optional truncation for structured extraction
            max_chars_structured = config.MAX_DOC_CHARS_STRUCTURED
            doc_preview_structured = document_text if not max_chars_structured else document_text[:max_chars_structured]
            base_prompt_spa = f"""
            You are an expert legal document analysis AI. Given the following document (type: {document_type}), extract structured information for an M&A style LOI/SPA with these fields. For each leaf field, return an object: {{"value": <raw string or null>, "normalized": <normalized value or null>, "source": {{"page": <int or null>, "snippet": <short quote>}}}}. Use null instead of guessing.

            Fields:
            - buyer_name, buyer_address, seller_name, seller_address, jurisdiction, document_type
            - financial_terms: purchase_price, currency, cash_at_closing, deferred_consideration, net_debt, working_capital, price_adjustments
            - dates: date_of_LOI, closing_date, longstop_date
            - key_terms: transaction_structure, material_contracts, regulatory_approvals, indemnification
            - parties: seller_guarantor, buyer_guarantor

            Document:
            {doc_preview_structured}...
            """

            base_prompt_term_sheet = f"""
            You are an expert venture financing/term sheet analyst. Extract structured metadata for a financing term sheet (LOI) with STRICT JSON. For each leaf field, return an object: {{"value": <raw string or null>, "normalized": <normalized value or null>, "source": {{"page": <int or null>, "snippet": <short quote>}}}}. Use null if not found.

            Top-level groups and fields:
            - issuer: name, entity_type, jurisdiction, share_capital_amount, currency, registered_office, registration_number
            - investors: primary_investor_name, investor_group_label
            - round: instrument_type, ranking, pricing_basis, pre_money_valuation_amount, currency, min_subscription_amount, min_total_investment_amount, post_money_valuation_amount
            - esop: exists, type, pool_max_percent, exercise_price_floor, vesting_total_years, vesting_cliff_years
            - use_of_funds: items[]
            - shareholders_agreement: must_join, agreement_date, governing_law, jurisdiction, duration_years
              - transfer_restrictions: rofr_exists, rofr_exceptions[], rofr_exercise_days, rofr_priority, free_transferability[], tag_along_full_exists, tag_along_full_trigger, tag_along_full_legal_ref, tag_along_proportionate_exists, drag_along_exists, drag_along_trigger
              - anti_dilution: type, exclusions[], conditions[]
              - information_rights: semi_annual, unaudited_due_days, audited_due_days, annual_budget_due, cap_table_update
            - founder_undertakings: non_compete_months, exclusivity_exists, non_solicitation_months, ip_assignment_required
            - leaver_provisions: good_leaver_exists, bad_leaver_exists, triggers[]
            - conditions_precedent: execution_deadline, non_binding_term_sheet, closing_conditions[], closing_deadline
            - confidentiality: status, permitted_disclosures[], update_obligation
            - signatures: issuer_signatory, investor_signatory, date_placeholder
            - cap_table: rows[] (shareholder, shares_number, ownership_percent)
            - defined_terms[]
            - risks_and_ambiguities[]
            - follow_up_questions[]

            Document:
            {doc_preview_structured}...
            """

            prompt = base_prompt_term_sheet if document_type in ("term_sheet", "securities_offering_term_sheet", "term_sheet_financing", "letter_of_intent_term_sheet") else base_prompt_spa
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.1
            )
            info_text = response.choices[0].message.content.strip()
            extracted_json = self._parse_json(info_text)
            return {"extracted_info": extracted_json, "document_type": document_type}
        except Exception as e:
            self.logger.error(f"Error extracting document information: {e}")
            return {"error": str(e), "document_type": document_type} 

    async def extract_semantic_sections(self, document_text: str) -> Dict[str, Any]:
        """Extract semantic sections with consistent JSON using GPT-4o-mini."""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Optional truncation for semantic sections
            max_chars_sections = config.MAX_DOC_CHARS_SECTIONS
            doc_preview_sections = document_text if not max_chars_sections else document_text[:max_chars_sections]
            prompt = f"""
            You are a legal document analyst. Segment the document into semantic sections and return strict JSON:
            {{
              "sections": [
                {{"title": str, "level": int, "start_char": int, "end_char": int}}
              ]
            }}
            Document:\n{doc_preview_sections}...
            """
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1200,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type", "sections": []}
            return data
        except Exception as e:
            self.logger.error(f"Error extracting semantic sections: {e}")
            return {"error": str(e), "sections": []}

    async def extract_chunk_facts(self, chunk_text: str, document_type: str) -> Dict[str, Any]:
        """Extract semantically discovered facts from a chunk. No hardcoded field list; the model should infer likely term-sheet/M&A facts.
        Returns strict JSON: {"facts": [{"key": str, "category": str, "value": str, "normalized": any, "evidence": str}]}
        """
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Optional truncation for chunk facts
            max_chunk_chars = config.MAX_CHUNK_CHARS_FACTS
            chunk_preview = chunk_text if not max_chunk_chars else chunk_text[:max_chunk_chars]
            prompt = f"""
            You are an expert legal data miner. Read the chunk and extract facts relevant to a {document_type}.
            Infer categories (e.g., issuer, investor, economics, valuation, instrument, esop, governance, rofr, tag_along, drag_along, anti_dilution, information_rights, cp_deadlines, confidentiality, signatures, cap_table, defined_terms, risk, follow_up).
            Return strict JSON with discovered facts and light normalization.
            Schema:
            {{
              "facts": [
                {{
                  "key": "pre_money_valuation" | "instrument_type" | "issuer_name" | ...,
                  "category": "economics" | "issuer" | "governance" | "cap_table" | "defined_terms" | "risk" | "cp" | "confidentiality" | ...,
                  "value": "raw string as appears",
                  "normalized": number|string|object|null,
                  "evidence": "short exact quote"
                }}
              ]
            }}
            Chunk:\n{chunk_preview}...
            """
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1400,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type", "facts": []}
            return data
        except Exception as e:
            self.logger.error(f"Error extracting chunk facts: {e}")
            return {"error": str(e), "facts": []}

    async def aggregate_facts(self, facts: list, document_type: str) -> Dict[str, Any]:
        """Aggregate a flat list of discovered facts into a rich, emergent metadata object.
        No hardcoded fields; the model infers groups (entities, economics, governance, cap_table, cp, confidentiality, defined_terms, risks, follow_ups, timelines, references) and nests appropriately.
        Returns strict JSON: {"metadata": {...}, "coverage": {...}}.
        """
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            prompt = f"""
            You are an expert legal knowledge organizer. Given a list of discovered facts for a {document_type}, aggregate them into a rich metadata object without relying on predefined fields. Infer logical groups, deduplicate, reconcile conflicts, and preserve provenance (keep evidence strings).
            Return strict JSON:
            {{
              "metadata": {{
                "entities": {{"people":[], "companies":[], "roles":[], "addresses":[]}},
                "economics": {{}},
                "governance": {{}},
                "cap_table": {{"rows":[], "totals":{{}}}},
                "information_rights": {{}},
                "conditions_precedent": {{}},
                "confidentiality": {{}},
                "defined_terms": [],
                "risks": [],
                "follow_ups": [],
                "timelines": [],
                "references": []
              }},
              "coverage": {{"fact_count": int, "groups": ["entities", "economics", ...]}}
            }}
            Facts (JSON array):\n{json.dumps(facts)[:6000]}...
            """
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type", "metadata": {}, "coverage": {}}
            return data
        except Exception as e:
            self.logger.error(f"Error aggregating facts: {e}")
            return {"error": str(e), "metadata": {}, "coverage": {}}

    async def extract_cap_table(self, document_text: str) -> Dict[str, Any]:
        """Extract capitalization table rows using GPT with strict JSON, then we will type/validate locally.
        Returns: {"rows": [{"shareholder": str, "shares": str, "ownership_pct": str, "evidence": str}], "found": bool}
        """
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Optional truncation for cap table extraction
            max_chars_cap = config.MAX_DOC_CHARS_CAP_TABLE
            doc_preview_cap = document_text if not max_chars_cap else document_text[:max_chars_cap]
            prompt = f"""
            Extract the capitalization table (if any) from the document. Look for headings like "Exhibit" or "Capitalization Table" and rows mapping shareholder to shares and percent.
            Return strict JSON:
            {{"rows": [{{"shareholder": str, "shares": str, "ownership_pct": str, "evidence": str}}], "found": bool}}
            Document:\n{doc_preview_cap}...
            """
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1600,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type", "rows": [], "found": False}
            return data
        except Exception as e:
            self.logger.error(f"Error extracting cap table: {e}")
            return {"error": str(e), "rows": [], "found": False}

    async def classify_sentences(self, chunk_text: str) -> Dict[str, Any]:
        """Classify sentences within a chunk by clause type. Returns: {"sentences": [{"text": str, "type": str}]}"""
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            # Optional truncation for sentence classification
            max_chunk_sent = config.MAX_CHUNK_CHARS_SENTENCES
            chunk_preview_sent = chunk_text if not max_chunk_sent else chunk_text[:max_chunk_sent]
            prompt = f"""
            Split the chunk into sentences and label each with a clause type from:
            [economics, governance, transfer_restrictions, anti_dilution, cp, founders_undertakings, confidentiality, information_rights, jurisdiction, signatures, cap_table, definitions, other].
            Return strict JSON: {{"sentences": [{{"text": str, "type": str}}]}}
            Chunk:\n{chunk_preview_sent}...
            """
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1600,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type", "sentences": []}
            return data
        except Exception as e:
            self.logger.error(f"Error classifying sentences: {e}")
            return {"error": str(e), "sentences": []}

    async def single_pass_ultra_extraction(self, document_text: str, document_type: str) -> Dict[str, Any]:
        """One-call ultra extractor: sections, facts, aggregated metadata, cap table, and schema.
        Returns strict JSON with keys: sections, facts, metadata, cap_table, structured_fields.
        """
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return {"error": "Client not available"}
        try:
            max_chars = config.MAX_DOC_CHARS_STRUCTURED
            doc_preview = document_text if not max_chars else document_text[:max_chars]
            prompt = f"""
            You are an expert legal data extractor. In ONE response, return ultra-rich metadata for a {document_type}.
            Strict JSON with keys:
            - sections: [{{title, level, start_char, end_char}}]
            - facts: [{{key, category, value, normalized, evidence}}]
            - metadata: aggregated groups (entities, economics, governance, cap_table, information_rights, conditions_precedent, confidentiality, defined_terms, risks, follow_ups, timelines, references)
            - cap_table: {{rows: [{{shareholder, shares, ownership_pct}}], totals: {{shares, pct}}}}
            - structured_fields: term-sheet schema (issuer, investors, round, esop, use_of_funds, shareholders_agreement with transfer_restrictions/anti_dilution/information_rights, founder_undertakings, leaver_provisions, conditions_precedent, confidentiality, signatures, cap_table, defined_terms, risks_and_ambiguities, follow_up_questions) with per-field {{value, normalized, source{{page,snippet}}}}
            Document:\n{doc_preview}
            """
            response = await self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=3000,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            data = self._parse_json(content)
            if not isinstance(data, dict):
                data = {"raw": content, "error": "invalid_type"}
            return data
        except Exception as e:
            self.logger.error(f"Error in single_pass_ultra_extraction: {e}")
            return {"error": str(e)}