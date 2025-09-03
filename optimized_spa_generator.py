#!/usr/bin/env python3
"""
Optimized SPA Generator - 100-Page Version
Uses the optimized modular prompt system with GPT-3.5 Turbo
Connects all 15 article files in sequential order
"""

import os
import time
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import re
import logging

# Import our optimized 100-page prompt system
from ultra_detailed_spa_prompts_100page import UltraDetailedSPAPrompts100Page, ClauseContext
from services.openai_service import OpenAIService

print('>>> LOADED drafting/optimized_spa_generator.py <<<')

@dataclass
class LOIAnalysisResult:
    """Structured result from LOI analysis"""
    transaction_type: str
    buyer_name: str
    seller_name: str
    target_company: str
    purchase_price: str
    industry: str
    jurisdiction: str
    key_assets: List[str]
    regulatory_considerations: List[str]
    closing_conditions: List[str]
    due_diligence_items: List[str]
    special_provisions: List[str]
    complexity_score: int

@dataclass
class SPASection:
    """Structure for a dynamically generated SPA section"""
    section_number: str
    title: str
    content: str
    subsections: List[dict]
    word_count: int
    dependencies: List[str]

class OptimizedSPAGenerator:
    """
    Optimized SPA Generator using the 100-page modular prompt system.
    Uses GPT-3.5 Turbo for cost efficiency and speed.
    """
    
    def __init__(self):
        # Initialize our optimized prompt system
        self.prompt_system = UltraDetailedSPAPrompts100Page()
        
        # Initialize LLM service (GPT-3.5 Turbo)
        self.llm_service = self._initialize_llm_service()
        
        # Context for chain prompting
        self.context = ClauseContext(
            previous_clauses=[],
            defined_terms={},
            legal_themes=[],
            cross_references={},
            transaction_context={}
        )
        
        # SPA structure mapping to our prompt system
        self.spa_structure = [
            {"section": "1", "title": "DEFINITIONS AND INTERPRETATION", "clauses": ["1.1", "1.2", "1.3"]},
            {"section": "2", "title": "PURCHASE AND SALE", "clauses": ["2.1", "2.2", "2.3", "2.4", "2.5"]},
            {"section": "3", "title": "CONDITIONS", "clauses": ["3.2"]},
            {"section": "4", "title": "REPRESENTATIONS", "clauses": ["4.1", "4.2", "4.3", "4.4", "4.5"]},
            {"section": "5", "title": "CLOSING", "clauses": ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6", "5.7"]},
            {"section": "6", "title": "WARRANTIES", "clauses": ["6.1", "6.2", "6.3", "6.4", "6.5"]},
            {"section": "7", "title": "GUARANTOR WARRANTIES", "clauses": ["7.1", "7.2", "7.3"]},
            {"section": "8", "title": "BUYER WARRANTIES", "clauses": ["8.1", "8.2"]},
            {"section": "9", "title": "CARVE OUT", "clauses": ["9.1", "9.2", "9.3", "9.4", "9.5", "9.6", "9.7", "9.8", "9.9", "9.10", "9.11", "9.12", "9.13", "9.14"]},
            {"section": "10", "title": "UNDERTAKINGS", "clauses": ["10.1", "10.2", "10.3", "10.4", "10.5", "10.6", "10.7", "10.8", "10.9", "10.10", "10.11", "10.12"]},
            {"section": "11", "title": "GUARANTEES", "clauses": ["11.1", "11.2"]},
            {"section": "12", "title": "COMPENSATION", "clauses": ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "12.8", "12.9", "12.10"]},
            {"section": "13", "title": "TAX COVENANT", "clauses": ["13.1"]},
            {"section": "14", "title": "PAYMENT", "clauses": ["14.1", "14.2", "14.3", "14.4", "14.5"]},
            {"section": "15", "title": "MISCELLANEOUS", "clauses": ["15.1", "15.2", "15.3", "15.4", "15.5", "15.6", "15.7", "15.8", "15.9", "15.10", "15.11"]}
        ]
    
    def _initialize_llm_service(self):
        """Initialize OpenAI service with GPT-3.5 Turbo"""
        try:
            openai_service = OpenAIService()
            print("✅ Using OpenAI (GPT-3.5-turbo) as primary LLM service")
            return openai_service
        except Exception as e:
            print(f"⚠️ OpenAI initialization failed: {e}")
            return None
    
    def analyze_loi_content(self, loi_content: str) -> LOIAnalysisResult:
        """Analyze LOI content to extract key information"""
        print("🔍 Analyzing LOI content...")
        
        # Simple analysis prompt
        analysis_prompt = f"""
Analyze this Letter of Intent and extract key information:

{loi_content[:2000]}...

Return JSON format:
{{
    "transaction_type": "stock_purchase|asset_purchase|merger",
    "buyer_name": "Name of buyer",
    "seller_name": "Name of seller", 
    "target_company": "Name of target company",
    "purchase_price": "Price if specified",
    "industry": "Industry sector",
    "jurisdiction": "Governing jurisdiction",
    "complexity_score": 7
}}
"""

        try:
            response = self.llm_service.generate_completion(analysis_prompt, temperature=0.1, max_tokens=1500)  # Increased for comprehensive analysis
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                analysis_data = json.loads(response[json_start:json_end])
                
                result = LOIAnalysisResult(
                    transaction_type=analysis_data.get("transaction_type", "stock_purchase"),
                    buyer_name=analysis_data.get("buyer_name", "[BUYER]"),
                    seller_name=analysis_data.get("seller_name", "[SELLER]"),
                    target_company=analysis_data.get("target_company", "[TARGET_COMPANY]"),
                    purchase_price=analysis_data.get("purchase_price", "[PURCHASE_PRICE]"),
                    industry=analysis_data.get("industry", "[INDUSTRY]"),
                    jurisdiction=analysis_data.get("jurisdiction", "[JURISDICTION]"),
                    key_assets=analysis_data.get("key_assets", []),
                    regulatory_considerations=analysis_data.get("regulatory_considerations", []),
                    closing_conditions=analysis_data.get("closing_conditions", []),
                    due_diligence_items=analysis_data.get("due_diligence_items", []),
                    special_provisions=analysis_data.get("special_provisions", []),
                    complexity_score=analysis_data.get("complexity_score", 7)
                )
                
                print(f"✅ Analysis complete - {result.complexity_score}/10 complexity")
                return result
                
        except Exception as e:
            print(f"⚠️ Analysis failed: {e}. Using fallback.")
            return self._create_fallback_analysis(loi_content)
    
    def _create_fallback_analysis(self, loi_content: str) -> LOIAnalysisResult:
        """Create fallback analysis from LOI content"""
        content_lower = loi_content.lower()
        
        # Extract basic information
        buyer_name = '[●]'
        seller_name = '[●]'
        target_company = '[●]'
        purchase_price = '[●]'
        
        # Try to extract actual names from LOI text
        lines = loi_content.split('\n')
        for line in lines:
            line = line.strip()
            if 'buyer:' in line.lower() and line.split(':')[1].strip():
                buyer_name = line.split(':')[1].strip()
            elif 'seller:' in line.lower() and line.split(':')[1].strip():
                seller_name = line.split(':')[1].strip()
            elif 'target' in line.lower() and 'company' in line.lower():
                if 'holdco' in line.lower() or 'newco' in line.lower():
                    target_company = line.strip()
        
        # Extract purchase price
        import re
        price_patterns = [
            r'EUR\s+([\d,]+\.?\d*)',
            r'USD\s+([\d,]+\.?\d*)',
            r'\$([\d,]+\.?\d*)',
            r'€([\d,]+\.?\d*)'
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, loi_content)
            if match:
                purchase_price = match.group(0)
                break
        
        # Guardrail: Log warning if any critical field is missing
        if buyer_name == '[●]' or seller_name == '[●]' or target_company == '[●]':
            print(f"[WARNING] Critical field(s) missing in LOI extraction: buyer_name={buyer_name}, seller_name={seller_name}, target_company={target_company}")
        
        return LOIAnalysisResult(
            transaction_type="stock_purchase",
            buyer_name=buyer_name,
            seller_name=seller_name,
            target_company=target_company,
            purchase_price=purchase_price,
            industry="Technology",
            jurisdiction="Delaware",
            key_assets=[],
            regulatory_considerations=[],
            closing_conditions=[],
            due_diligence_items=[],
            special_provisions=[],
            complexity_score=7
        )
    
    def generate_clause_content(self, clause_method: str, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> str:
        """Generate content for a specific clause using our optimized prompt system"""
        try:
            # Get the prompt from our optimized system
            if hasattr(self.prompt_system, clause_method):
                prompt_method = getattr(self.prompt_system, clause_method)
                prompt = prompt_method(analysis, structured_fields, self.context)
                
                # Generate content using GPT-3.5 Turbo with increased token limit for comprehensive clauses
                response = self.llm_service.generate_completion(prompt, temperature=0.3, max_tokens=3000)
                
                # Update context for chain prompting
                self.context.previous_clauses.append(f"Generated {clause_method}")
                
                return response
            else:
                print(f"⚠️ Clause method {clause_method} not found")
                return f"## {clause_method.replace('_', ' ').title()}\n\n[Content to be generated]"
                
        except Exception as e:
            print(f"⚠️ Error generating {clause_method}: {e}")
            return f"## {clause_method.replace('_', ' ').title()}\n\n[Error generating content: {e}]"
    
    def generate_section_content(self, section_info: Dict[str, Any], structured_fields: Dict[str, Any]) -> str:
        """Generate content for an entire section"""
        section_number = section_info["section"]
        section_title = section_info["title"]
        clauses = section_info["clauses"]
        buyer_name = structured_fields.get("buyer_name", "")
        seller_name = structured_fields.get("seller_name", "")
        target_company = structured_fields.get("target_company", "•")
        purchase_price = structured_fields.get("purchase_price", "")
        print(f"[DEBUG] Section {section_number} using: buyer_name='{buyer_name}', seller_name='{seller_name}', target_company='{target_company}', purchase_price='{purchase_price}'")
        # Section header
        content = f"# ARTICLE {section_number} - {section_title}\n\n"
        # Generate each clause in the section
        for clause in clauses:
            clause_method = f"get_article_{section_number}_clause_{clause.replace('.', '_')}_prompt"
            print(f"  🔧 Generating clause {clause} with: buyer_name='{buyer_name}', seller_name='{seller_name}', target_company='{target_company}', purchase_price='{purchase_price}'")
            clause_content = self.generate_clause_content(clause_method, structured_fields, structured_fields)
            # Format clause content
            content += f"## {clause} - {self._get_clause_title(clause, section_title)}\n\n"
            content += clause_content
            content += "\n\n"
            # Small delay to avoid rate limiting
            time.sleep(0.5)
        # Forceful replacement for all placeholders
        content = forceful_party_placeholder_replacement(content, buyer_name, seller_name, target_company, structured_fields)
        # Debug: check for leftovers
        leftovers = re.findall(r'\[BUYER\]|\[SELLER\]|\[TARGET COMPANY\]|BUYER|SELLER|TARGET COMPANY|Purchaser|Vendor|Acquirer|Counterparty', content, re.IGNORECASE)
        if leftovers:
            print(f"[ERROR] Unreplaced party placeholders in section {section_number}: {set(leftovers)}")
            raise ValueError(f"Unreplaced party placeholders in section {section_number}: {set(leftovers)}")
        print(f"[DEBUG] All party placeholders replaced in section {section_number}")
        return content
    
    def _normalize_structured_fields(self, structured_fields: Any) -> Dict[str, str]:
        """Normalize structured_fields input to a simple dict of field_name: value"""
        normalized = {}
        if isinstance(structured_fields, list):
            for field in structured_fields:
                if isinstance(field, dict) and 'field_name' in field and 'extracted_value' in field:
                    # Safely extract string value
                    extracted_value = field['extracted_value']
                    if isinstance(extracted_value, dict):
                        # For rich dict values, extract meaningful string
                        if 'normalized' in extracted_value:
                            normalized[field['field_name'].lower()] = str(extracted_value['normalized'])
                        elif 'value' in extracted_value:
                            normalized[field['field_name'].lower()] = str(extracted_value['value'])
                        else:
                            normalized[field['field_name'].lower()] = str(extracted_value)
                    else:
                        normalized[field['field_name'].lower()] = str(extracted_value)
        elif isinstance(structured_fields, dict):
            for key, value in structured_fields.items():
                if isinstance(value, dict) and 'value' in value:
                    # Safely extract string value from rich dict
                    inner_value = value['value']
                    if isinstance(inner_value, dict):
                        if 'normalized' in inner_value:
                            normalized[key.lower()] = str(inner_value['normalized'])
                        elif 'value' in inner_value:
                            normalized[key.lower()] = str(inner_value['value'])
                        else:
                            normalized[key.lower()] = str(inner_value)
                    else:
                        normalized[key.lower()] = str(inner_value)
                else:
                    normalized[key.lower()] = str(value)
        
        # Ensure target_company is properly mapped
        if 'target_company_name' in normalized and not normalized.get('target_company'):
            normalized['target_company'] = normalized['target_company_name']
        
        return normalized

    def _get_clause_title(self, clause: str, section_title: str) -> str:
        """Extract or generate clause title"""
        title_match = re.match(r'^#+\s*(.*)', clause.strip())
        return title_match.group(1) if title_match else f"{section_title} Provision"

    def generate_complete_spa_markdown(self, loi_content: str, structured_fields: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None) -> Tuple[str, Dict[str, Any]]:
        """Generate complete 100-page SPA markdown with enhanced structure"""
        print("📝 Starting comprehensive SPA generation...")
        
        # Normalize structured fields
        normalized_fields = self._normalize_structured_fields(structured_fields or {})
        
        # Analyze LOI content
        analysis = self.analyze_loi_content(loi_content)
        
        # Update context with analysis
        self.context.transaction_context = {
            "transaction_type": analysis.transaction_type,
            "industry": analysis.industry,
            "jurisdiction": analysis.jurisdiction,
            "purchase_price": analysis.purchase_price
        }
        
        # Prepare metadata
        metadata = {
            "generation_date": datetime.now().isoformat(),
            "section_count": 0,
            "word_count": 0,
            "complexity_score": analysis.complexity_score,
            "industry_specific_terms": len(analysis.special_provisions)
        }
        
        # Generate complete content
        content = self._generate_document_header(normalized_fields)
        
        for section_info in self.spa_structure:
            section_content = self.generate_section_content(section_info, normalized_fields)
            content += section_content
            metadata["section_count"] += 1
            metadata["word_count"] += len(section_content.split())
            
        content += self._generate_document_footer(normalized_fields)
        
        print("✅ Comprehensive SPA generation completed!")
        return content, metadata

    def _generate_document_header(self, normalized_fields: Dict[str, str]) -> str:
        """Generate enhanced document header with normalized fields"""
        buyer_name = normalized_fields.get('buyer', '')
        seller_name = normalized_fields.get('seller', '')
        target_company = normalized_fields.get('target_company', '•')
        purchase_price = normalized_fields.get('enterprise_value_price', '')
        
        return f"""# STOCK PURCHASE AGREEMENT\n\n**Date:** {datetime.now().strftime('%B %d, %Y')}\n**Parties:** {buyer_name} (Buyer) and {seller_name} (Seller)\n**Purchase Price:** {purchase_price}\n\n---\n\n"""

    def _generate_document_footer(self, normalized_fields: Dict[str, str]) -> str:
        """Generate enhanced document footer with normalized fields"""
        buyer_name = normalized_fields.get('buyer', '')
        seller_name = normalized_fields.get('seller', '')
        target_company = normalized_fields.get('target_company', '•')
        
        return f"""
# SIGNATURES

**IN WITNESS WHEREOF**, the parties have executed this Stock Purchase Agreement as of the date first written above.

**BUYER:**
{buyer_name}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER:**
{seller_name}

By: _________________________
Name: _______________________
Title: ______________________

**TARGET COMPANY:**
{target_company}

By: _________________________
Name: _______________________
Title: ______________________
"""

    def save_spa_markdown(self, content: str, metadata: Dict[str, Any], session_id: str) -> Dict[str, str]:
        """Save the generated SPA to files"""
        # Create output directory
        output_dir = Path("generated_spas") / session_id
        output_dir.mkdir(parents=True, exist_ok=True)
        # Try to get buyer, seller, and target company names from metadata or content
        buyer_name = ""
        seller_name = ""
        target_company = ""
        if metadata and 'analysis' in metadata:
            analysis = metadata['analysis']
            buyer_name = analysis.get('buyer_name', '') if isinstance(analysis, dict) else getattr(analysis, 'buyer_name', '')
            seller_name = analysis.get('seller_name', '') if isinstance(analysis, dict) else getattr(analysis, 'seller_name', '')
            target_company = analysis.get('target_company', '') if isinstance(analysis, dict) else getattr(analysis, 'target_company', '')
        # Fallback: try to extract from content (not ideal, but safe fallback)
        if not buyer_name or not seller_name:
            import re
            match_buyer = re.search(r"Parties:\s*(.*?)\s*\(Buyer\)", content)
            match_seller = re.search(r"Parties:.*?and\s*(.*?)\s*\(Seller\)", content)
            if match_buyer:
                buyer_name = match_buyer.group(1).strip()
            if match_seller:
                seller_name = match_seller.group(1).strip()
        if not target_company:
            target_company = '•'
        # Create structured_fields from metadata for placeholder replacement
        structured_fields_from_metadata = {}
        if metadata and 'analysis' in metadata:
            analysis = metadata['analysis']
            if isinstance(analysis, dict):
                structured_fields_from_metadata = {
                    'buyer_name': analysis.get('buyer_name', buyer_name),
                    'seller_name': analysis.get('seller_name', seller_name),
                    'target_company': analysis.get('target_company', target_company),
                    'purchase_price': analysis.get('purchase_price', ''),
                    'closing_date': analysis.get('closing_date', ''),
                    'governing_law': analysis.get('jurisdiction', ''),
                    'seller_guarantor': analysis.get('seller_guarantor', ''),
                    'buyer_guarantor': analysis.get('buyer_guarantor', ''),
                    'material_contracts': analysis.get('material_contracts', ''),
                    'regulatory_approvals': analysis.get('regulatory_approvals', ''),
                    'indemnification': analysis.get('indemnification', ''),
                    'payment_structure': analysis.get('payment_structure', '')
                }
            else:
                # Handle case where analysis is an object
                structured_fields_from_metadata = {
                    'buyer_name': getattr(analysis, 'buyer_name', buyer_name),
                    'seller_name': getattr(analysis, 'seller_name', seller_name),
                    'target_company': getattr(analysis, 'target_company', target_company),
                    'purchase_price': getattr(analysis, 'purchase_price', ''),
                    'closing_date': getattr(analysis, 'closing_date', ''),
                    'governing_law': getattr(analysis, 'jurisdiction', ''),
                    'seller_guarantor': getattr(analysis, 'seller_guarantor', ''),
                    'buyer_guarantor': getattr(analysis, 'buyer_guarantor', ''),
                    'material_contracts': getattr(analysis, 'material_contracts', ''),
                    'regulatory_approvals': getattr(analysis, 'regulatory_approvals', ''),
                    'indemnification': getattr(analysis, 'indemnification', ''),
                    'payment_structure': getattr(analysis, 'payment_structure', '')
                }
        
        # Forceful replacement for all placeholders before saving
        content = forceful_party_placeholder_replacement(content, buyer_name, seller_name, target_company, structured_fields_from_metadata)
        # Debug: check for leftovers
        leftovers = re.findall(r'\[BUYER\]|\[SELLER\]|\[TARGET COMPANY\]|BUYER|SELLER|TARGET COMPANY|Purchaser|Vendor|Acquirer|Counterparty', content, re.IGNORECASE)
        if leftovers:
            print(f"[ERROR] Unreplaced party placeholders in save_spa_markdown: {set(leftovers)}")
            raise ValueError(f"Unreplaced party placeholders in save_spa_markdown: {set(leftovers)}")
        print(f"[DEBUG] All party placeholders replaced in save_spa_markdown")
        # Save markdown file
        spa_file_md = output_dir / f"SPA_{session_id}.md"
        with open(spa_file_md, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Save plain text version
        import re
        plain_text = re.sub(r'[#*_`]', '', content)
        spa_file_txt = output_dir / f"SPA_{session_id}.txt"
        with open(spa_file_txt, 'w', encoding='utf-8') as f:
            f.write(plain_text)
        
        # Save metadata
        metadata_file = output_dir / f"metadata_{session_id}.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return {
            "spa_markdown_path": str(spa_file_md),
            "spa_text_path": str(spa_file_txt),
            "metadata_path": str(metadata_file)
        }
    
    def stream_spa_sections(self, loi_content: str, structured_fields: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None):
        """Stream SPA sections as they are generated"""
        print("🌊 Starting streaming SPA generation...")
        
        # Normalize structured fields
        normalized_fields = self._normalize_structured_fields(structured_fields or {})
        
        # Analyze LOI content
        analysis = self.analyze_loi_content(loi_content)
        
        # Update context with analysis
        self.context.transaction_context = {
            "transaction_type": analysis.transaction_type,
            "industry": analysis.industry,
            "jurisdiction": analysis.jurisdiction,
            "purchase_price": analysis.purchase_price
        }
        
        # Document header
        yield self._generate_document_header(normalized_fields)
        
        # Generate each section
        total_sections = len(self.spa_structure)
        for i, section_info in enumerate(self.spa_structure, 1):
            print(f"📋 Streaming Section {i}/{total_sections}")
            
            section_content = self.generate_section_content(section_info, normalized_fields)
            yield section_content
            
            # Add section separator
            if i < total_sections:
                yield "---\n\n"
        
        # Document footer
        yield self._generate_document_footer(normalized_fields)
        print("✅ Streaming SPA generation completed!")

    def stream_enhanced_spa_sections(self, loi_content: str, structured_fields: Optional[Dict[str, Any]] = None, 
                                   orchestrated_clauses: Optional[Dict[str, str]] = None,
                                   clause_mapping: Optional[Dict[str, List[Dict[str, Any]]]] = None,
                                   session_id: Optional[str] = None):
        """
        Enhanced streaming SPA generation that incorporates orchestrated clauses and clause library context
        """
        print("🌊✨ Starting enhanced streaming SPA generation with clause library integration...")
        
        # Initialize structured fields if not provided
        if structured_fields is None:
            structured_fields = {}
        
        # Document header
        buyer_name = structured_fields.get("buyer_name", "")
        seller_name = structured_fields.get("seller_name", "")
        target_company = structured_fields.get("target_company", "•")
        purchase_price = structured_fields.get("purchase_price", "")
        header = f"""# STOCK PURCHASE AGREEMENT\n\n**Date:** {datetime.now().strftime('%B %d, %Y')}\n**Parties:** {buyer_name} (Buyer) and {seller_name} (Seller)\n**Purchase Price:** {purchase_price}\n\n---\n\n"""
        yield header
        
        # Generate each section with enhanced context
        total_sections = len(self.spa_structure)
        for i, section_info in enumerate(self.spa_structure, 1):
            print(f"📋✨ Streaming Enhanced Section {i}/{total_sections} with clause library context")
            
            # Generate enhanced section content
            section_content = self._generate_enhanced_section_content(
                section_info, 
                structured_fields, 
                orchestrated_clauses, 
                clause_mapping,
                i
            )
            yield section_content
            
            # Add section separator
            if i < total_sections:
                yield "---\n\n"
        
        # Document footer
        footer = f"""
# SIGNATURES

**IN WITNESS WHEREOF**, the parties have executed this Stock Purchase Agreement as of the date first written above.

**BUYER:**
{buyer_name}

By: _________________________
Name: _______________________
Title: ______________________

**SELLER:**
{seller_name}

By: _________________________
Name: _______________________
Title: ______________________

**TARGET COMPANY:**
{target_company}

By: _________________________
Name: _______________________
Title: ______________________
"""
        yield footer
        print("✅ Enhanced streaming SPA generation completed!")

    def _generate_enhanced_section_content(self, section_info: Dict[str, Any], structured_fields: Dict[str, Any],
                                         orchestrated_clauses: Optional[Dict[str, str]] = None,
                                         clause_mapping: Optional[Dict[str, List[Dict[str, Any]]]] = None,
                                         section_number: int = 1) -> str:
        """
        Generate enhanced section content using orchestrated clauses and clause library context
        """
        try:
            # Ensure structured_fields is a dictionary, not a string
            if isinstance(structured_fields, str):
                logging.warning("structured_fields received as string, converting to empty dict")
                structured_fields = {}
            elif structured_fields is None:
                structured_fields = {}
            
            # Normalize structured_fields if it's in list format
            normalized_fields = self._normalize_structured_fields(structured_fields)
            
            # Extract section details with proper defaults
            article_number = section_info.get("article", section_number) if isinstance(section_info, dict) else section_number
            section_title = section_info.get("title", f"Article {article_number}") if isinstance(section_info, dict) else f"Article {article_number}"
            clauses = section_info.get("clauses", []) if isinstance(section_info, dict) else []
            
            section_content = f"## {section_title}\n\n"
            
            # Check if we have orchestrated clauses for this article
            orchestrated_clause_key = f"get_article_{article_number}_clause_{article_number}_1_prompt"
            has_orchestrated_content = (orchestrated_clauses and 
                                      isinstance(orchestrated_clauses, dict) and
                                      orchestrated_clause_key in orchestrated_clauses)
            
            if has_orchestrated_content:
                print(f"🎯 Using orchestrated clause for Article {article_number}")
                
                # Use the orchestrated clause content
                orchestrated_content = orchestrated_clauses[orchestrated_clause_key]
                
                # Add clause library context if available
                article_key = f"article_{article_number}"
                if clause_mapping and isinstance(clause_mapping, dict) and article_key in clause_mapping:
                    relevant_clauses = clause_mapping[article_key][:2]  # Use top 2 most relevant
                    if relevant_clauses:
                        print(f"📚 Adding clause library context for Article {article_number}")
                        # Add a subtle reference to the clause library influence
                        section_content += f"*Note: This section incorporates best practices from {len(relevant_clauses)} similar agreements.*\n\n"
                
                # Clean up and format the orchestrated content
                cleaned_content = str(orchestrated_content).strip()
                if not cleaned_content.startswith("###"):
                    section_content += f"### {article_number}.1 {section_title}\n\n"
                section_content += cleaned_content + "\n\n"
                
            else:
                print(f"📝 Using fallback generation for Article {article_number}")
                
                # Fallback to standard generation
                for clause_info in clauses:
                    if isinstance(clause_info, dict):
                        clause_title = self._get_clause_title(clause_info.get("method", ""), section_title)
                        clause_number = clause_info.get("number", "1")
                        method_name = clause_info.get("method", "")
                    else:
                        # Handle case where clause_info might be a string or number
                        clause_title = section_title
                        clause_number = str(clause_info)
                        method_name = f"get_article_{article_number}_clause_{article_number}_{clause_number}_prompt"
                    
                    # Generate clause using standard method
                    try:
                        clause_content = self.generate_clause_content(
                            method_name, 
                            None,  # No analysis object available
                            normalized_fields
                        )
                        
                        section_content += f"### {article_number}.{clause_number} {clause_title}\n\n"
                        section_content += clause_content + "\n\n"
                        
                    except Exception as e:
                        print(f"⚠️ Error generating clause {method_name}: {e}")
                        # Add placeholder content
                        section_content += f"### {article_number}.{clause_number} {clause_title}\n\n"
                        section_content += f"[To be completed - {clause_title}]\n\n"
            
            return section_content
            
        except Exception as e:
            print(f"❌ Error generating enhanced section content: {e}")
            import traceback
            traceback.print_exc()
            # Return fallback content
            return f"## {section_info.get('title', 'Article') if isinstance(section_info, dict) else 'Article'}\n\n[Content generation error - please review]\n\n"

# --- Utility function for forceful replacement ---
def forceful_party_placeholder_replacement(text, buyer_name, seller_name, target_company, structured_fields=None):
    import re
    
    # If structured_fields is provided, use it for comprehensive replacement
    if structured_fields:
        # Helper function to safely extract string values from rich dict structures
        def safe_extract_field_value(data, key, default=""):
            value = data.get(key, default)
            if isinstance(value, dict):
                if 'normalized' in value and value['normalized']:
                    return str(value['normalized'])
                elif 'value' in value and value['value']:
                    return str(value['value'])
                else:
                    return str(value)
            return str(value) if value else default
        
        # Extract additional fields from structured_fields safely
        purchase_price = safe_extract_field_value(structured_fields, "purchase_price", "")
        payment_structure = safe_extract_field_value(structured_fields, "payment_structure", "")
        closing_date = safe_extract_field_value(structured_fields, "closing_date", "")
        governing_law = safe_extract_field_value(structured_fields, "governing_law", "")
        seller_guarantor = safe_extract_field_value(structured_fields, "seller_guarantor", "")
        buyer_guarantor = safe_extract_field_value(structured_fields, "buyer_guarantor", "")
        material_contracts = safe_extract_field_value(structured_fields, "material_contracts", "")
        regulatory_approvals = safe_extract_field_value(structured_fields, "regulatory_approvals", "")
        indemnification = safe_extract_field_value(structured_fields, "indemnification", "")
        
        # Comprehensive patterns including all extracted data
        patterns = [
            # Generic terms
            (r'\b[Pp]urchaser\b', buyer_name),
            # Generic terms
            (r'\b[Bb]uyer\b', buyer_name),
            (r'\b[Ss]eller\b', seller_name),
            (r'\b[Vv]endor\b', seller_name),
            (r'\b[Tt]arget [Cc]ompany\b', target_company),
            (r'\b[Tt]arget\b', target_company),
            (r'\b[Cc]ompany\b', target_company),
            (r'\b[Ss]ubject [Cc]ompany\b', target_company),
            (r'\b[Pp]urchased [Ee]ntity\b', target_company),
            
            # Bracket-style placeholders
            (r'\[BUYER\]', buyer_name),
            (r'\[SELLER\]', seller_name),
            (r'\[TARGET\]', target_company),
            (r'\[TARGET_COMPANY\]', target_company),
                         (r'\[PURCHASE_PRICE\]', purchase_price if purchase_price else payment_structure if payment_structure else '[PURCHASE_PRICE]'),
            (r'\[CLOSING_DATE\]', closing_date if closing_date else '[CLOSING_DATE]'),
            (r'\[JURISDICTION\]', governing_law if governing_law else '[JURISDICTION]'),
            (r'\[SELLER_GUARANTOR\]', seller_guarantor if seller_guarantor else '[SELLER_GUARANTOR]'),
            (r'\[BUYER_GUARANTOR\]', buyer_guarantor if buyer_guarantor else '[BUYER_GUARANTOR]'),
            (r'\[MATERIAL_CONTRACTS\]', material_contracts if material_contracts else '[MATERIAL_CONTRACTS]'),
            (r'\[REGULATORY_APPROVALS\]', regulatory_approvals if regulatory_approvals else '[REGULATORY_APPROVALS]'),
            (r'\[INDEMNIFICATION\]', indemnification if indemnification else '[INDEMNIFICATION]'),
            (r'\[PAYMENT_STRUCTURE\]', payment_structure if payment_structure else '[PAYMENT_STRUCTURE]'),
            
            # Bullet point placeholders
            (r'●', buyer_name if 'buyer' in text.lower() else seller_name if 'seller' in text.lower() else target_company),
            
            # Parentheses placeholders
            (r'\(Buyer\)', buyer_name),
            (r'\(Seller\)', seller_name),
            (r'\(Target\)', target_company)
        ]
    else:
        # Fallback to basic patterns
        patterns = [
            # Generic terms
            (r'\b[Pp]urchaser\b', buyer_name),
            # Generic terms
            (r'\b[Bb]uyer\b', buyer_name),
            (r'\b[Ss]eller\b', seller_name),
            (r'\b[Vv]endor\b', seller_name),
            (r'\b[Tt]arget [Cc]ompany\b', target_company),
            (r'\b[Tt]arget\b', target_company),
            (r'\b[Cc]ompany\b', target_company),
            (r'\b[Ss]ubject [Cc]ompany\b', target_company),
            (r'\b[Pp]urchased [Ee]ntity\b', target_company),
            
            # Bracket-style placeholders
            (r'\[BUYER\]', buyer_name),
            (r'\[SELLER\]', seller_name),
            (r'\[TARGET\]', target_company),
            (r'\[TARGET_COMPANY\]', target_company),
            
            # Bullet point placeholders
            (r'●', buyer_name if 'buyer' in text.lower() else seller_name if 'seller' in text.lower() else target_company),
            
            # Parentheses placeholders
            (r'\(Buyer\)', buyer_name),
            (r'\(Seller\)', seller_name),
            (r'\(Target\)', target_company)
        ]
    
    # First, protect definition labels from replacement
    text = re.sub(r'(1\.1\.[23]\s*")([^"]*)(")', r'\1PROTECTED_\2\3', text)
    
    for pattern, replacement in patterns:
        if replacement and not replacement.startswith('['):  # Only replace if we have a value and it's not a preserved placeholder
            text = re.sub(pattern, replacement, text)
    
    # Restore definition labels
    text = re.sub(r'PROTECTED_Buyer', 'Buyer', text)
    text = re.sub(r'PROTECTED_Seller', 'Seller', text)
    
    return text

# def main():
#     from services.openai_service import OpenAIService
#     import asyncio
#     
#     async def test_run():
#         loi_content = """Sample LOI content here"""
#         structured_fields = {
#             "buyer_name": "Athena Capital Partners LLP",
#             "seller_name": "NordGlobe AB",
#             "target_company": "Target Co",
#             "purchase_price": "EUR 52,000,000"
#         }
#         
#         generator = OptimizedSPAGenerator()
#         
#         # Test streaming
#         async for section in generator.stream_spa_sections_async(loi_content, structured_fields):
#             print(section)
#             print("\n---\n")
#         
#         # Test complete generation
#         content, metadata = await generator.generate_complete_spa_async(loi_content, structured_fields)
#         print(f"Metadata: {metadata}")
#     
#     asyncio.run(test_run())
# 
# if __name__ == "__main__":
#     main() 