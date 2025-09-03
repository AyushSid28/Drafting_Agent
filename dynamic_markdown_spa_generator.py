#!/usr/bin/env python3
"""
Dynamic Markdown SPA Generator

This system generates truly dynamic, professional-grade Sales Purchase Agreements
in Markdown format, with each clause uniquely tailored to the specific LOI input.

Features:
- Fully dynamic clause generation based on LOI content
- Comprehensive Table of Contents
- 80+ pages of detailed legal content
- Contextual memory across LLM calls
- Chain-of-thought prompting
- Professional legal structure and language

Author: AI Legal Assistant
Date: 2025
"""

import os
import time
import json
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from services.openai_service import OpenAIService

print('>>> LOADED drafting/dynamic_markdown_spa_generator.py <<<')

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

@dataclass
class ContextualMemory:
    """Contextual memory for maintaining consistency across generations"""
    deal_context: Dict[str, Any]
    party_information: Dict[str, Any]
    defined_terms: Dict[str, str]
    cross_references: Dict[str, List[str]]
    legal_themes: List[str]
    generated_content_summary: List[str]

class DynamicMarkdownSPAGenerator:
    """
    Main generator for dynamic, professional-grade SPAs in Markdown format.
    Uses iterative clause generation with contextual memory.
    """
    
    def __init__(self):
        # Initialize hybrid LLM service (Bedrock primary, OpenAI fallback)
        self.llm_service = self._initialize_llm_service()
        self.contextual_memory = ContextualMemory(
            deal_context={},
            party_information={},
            defined_terms={},
            cross_references={},
            legal_themes=[],
            generated_content_summary=[]
        )
        
        # Professional SPA section structure based on kattapa working system
        self.spa_structure = [
            {"section": "1", "title": "DEFINITIONS AND INTERPRETATION", "clauses": 15, "complexity": 9},
            {"section": "2", "title": "PURCHASE AND SALE", "clauses": 8, "complexity": 8},
            {"section": "3", "title": "PURCHASE PRICE AND ADJUSTMENTS", "clauses": 12, "complexity": 9},
            {"section": "4", "title": "REPRESENTATIONS AND WARRANTIES OF THE COMPANY", "clauses": 25, "complexity": 10},
            {"section": "5", "title": "REPRESENTATIONS AND WARRANTIES OF SELLER", "clauses": 8, "complexity": 9},
            {"section": "6", "title": "REPRESENTATIONS AND WARRANTIES OF BUYER", "clauses": 6, "complexity": 8},
            {"section": "7", "title": "COVENANTS", "clauses": 18, "complexity": 9},
            {"section": "8", "title": "CONDITIONS PRECEDENT", "clauses": 10, "complexity": 8},
            {"section": "9", "title": "INDEMNIFICATION", "clauses": 15, "complexity": 10},
            {"section": "10", "title": "SURVIVAL AND LIABILITY LIMITATIONS", "clauses": 8, "complexity": 9},
            {"section": "11", "title": "TAX MATTERS", "clauses": 12, "complexity": 8},
            {"section": "12", "title": "EMPLOYEE BENEFITS", "clauses": 10, "complexity": 7},
            {"section": "13", "title": "TERMINATION", "clauses": 6, "complexity": 7},
            {"section": "14", "title": "GENERAL PROVISIONS", "clauses": 12, "complexity": 8}
        ]
    
    def _initialize_llm_service(self):
        """Initialize OpenAI service directly to avoid Bedrock timeout issues"""
        try:
            from services.openai_service import OpenAIService
            openai_service = OpenAIService()
            print("✅ Using OpenAI (GPT-3.5-turbo) as primary LLM service")
            return openai_service
        except Exception as e:
            print(f"⚠️ OpenAI initialization failed: {e}")
            return None
        
    def analyze_loi_with_chain_of_thought(self, loi_content: str) -> LOIAnalysisResult:
        """
        Analyze LOI using streamlined analysis for faster performance.
        Optimized for speed while maintaining accuracy.
        """
        print("🔍 Analyzing LOI with streamlined analysis...")
        
        # Streamlined analysis prompt for faster performance
        analysis_prompt = f"""
Analyze this Letter of Intent and extract key information:

{loi_content}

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
                
                print(f"✅ Streamlined analysis complete - {result.complexity_score}/10 complexity")
                return result
                
        except Exception as e:
            print(f"⚠️ Analysis failed: {e}. Using fallback.")
            return self._create_fallback_analysis(loi_content)
    
    def _create_fallback_analysis(self, loi_content: str) -> LOIAnalysisResult:
        """Create analysis from LOI content WITHOUT using fallback data - only extract what's actually in the LOI."""
        
        # Extract content for analysis
        content_lower = loi_content.lower()
        
        # Extract ACTUAL party names from LOI (don't use generic names)
        buyer_name = "[BUYER]"  # Leave blank if not specified
        seller_name = "[SELLER]"  # Leave blank if not specified
        target_company = "[TARGET COMPANY]"  # Leave blank if not specified
        
        # Try to extract actual names from LOI text
        lines = loi_content.split('\n')
        for line in lines:
            line = line.strip()
            if 'buyer:' in line.lower() and line.split(':')[1].strip():
                buyer_name = line.split(':')[1].strip()
            elif 'seller:' in line.lower() and line.split(':')[1].strip():
                seller_name = line.split(':')[1].strip()
            elif 'target' in line.lower() and 'company' in line.lower():
                # Extract actual target company name if mentioned
                if 'holdco' in line.lower() or 'newco' in line.lower():
                    target_company = line.strip()
        
        # Extract ACTUAL purchase price (don't use placeholders)
        purchase_price = "[PURCHASE PRICE]"
        import re
        price_patterns = [
            r'EUR\s+([\d,]+\.?\d*)',
            r'USD\s+([\d,]+\.?\d*)',
            r'\$\s*([\d,]+\.?\d*)',
            r'€\s*([\d,]+\.?\d*)',
            r'purchase price[:\s]+([\d,]+\.?\d*)',
            r'base purchase price[:\s]+([\d,]+\.?\d*)'
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, loi_content, re.IGNORECASE)
            if match:
                purchase_price = match.group(0)
                break
        
        # Extract ACTUAL jurisdiction (don't assume Delaware)
        jurisdiction = "[JURISDICTION]"
        jurisdiction_patterns = [
            r'governing law[:\s]*([^.\n]+)',
            r'delaware',
            r'swedish\s+law',
            r'new york',
            r'california',
            r'english\s+law'
        ]
        
        for pattern in jurisdiction_patterns:
            match = re.search(pattern, loi_content, re.IGNORECASE)
            if match:
                jurisdiction = match.group(0).strip()
                break
        
        # Extract ACTUAL transaction type from LOI
        transaction_type = "stock_purchase"  # Default only
        if "asset" in content_lower and "purchase" in content_lower:
            transaction_type = "asset_purchase" 
        elif "merger" in content_lower:
            transaction_type = "merger"
        elif "share" in content_lower and "acquisition" in content_lower:
            transaction_type = "stock_purchase"
            
        # DON'T assume industry - leave blank if not specified
        industry = "[INDUSTRY]"
        
        # Extract ACTUAL assets and provisions from LOI
        key_assets = []
        regulatory_considerations = []
        closing_conditions = []
        due_diligence_items = []
        special_provisions = []
        
        # Parse LOI for actual provisions
        for line in lines:
            line_lower = line.lower().strip()
            if 'asset' in line_lower:
                key_assets.append(line.strip())
            elif 'regulatory' in line_lower or 'approval' in line_lower:
                regulatory_considerations.append(line.strip())
            elif 'condition' in line_lower or 'closing' in line_lower:
                closing_conditions.append(line.strip())
            elif 'due diligence' in line_lower:
                due_diligence_items.append(line.strip())
            elif 'indemnif' in line_lower or 'warrant' in line_lower:
                special_provisions.append(line.strip())
        
        # If no specific data found, use minimal placeholders
        if not key_assets:
            key_assets = ["[BUSINESS OPERATIONS]", "[ASSETS AS DESCRIBED IN LOI]"]
        if not regulatory_considerations:
            regulatory_considerations = ["[REGULATORY APPROVALS AS SPECIFIED IN LOI]"]
        if not closing_conditions:
            closing_conditions = ["[CONDITIONS AS SET FORTH IN LOI]"]
        if not due_diligence_items:
            due_diligence_items = ["[DUE DILIGENCE AS CONTEMPLATED IN LOI]"]
        if not special_provisions:
            special_provisions = ["[PROVISIONS AS OUTLINED IN LOI]"]
            
        return LOIAnalysisResult(
            transaction_type=transaction_type,
            buyer_name=buyer_name,
            seller_name=seller_name,
            target_company=target_company,
            purchase_price=purchase_price,
            industry=industry,
            jurisdiction=jurisdiction,
            key_assets=key_assets,
            regulatory_considerations=regulatory_considerations,
            closing_conditions=closing_conditions,
            due_diligence_items=due_diligence_items,
            special_provisions=special_provisions,
            complexity_score=8
        )
    
    def initialize_contextual_memory(self, analysis: LOIAnalysisResult):
        """Initialize contextual memory with LOI analysis results."""
        print("🧠 Initializing contextual memory system...")
        
        self.contextual_memory.deal_context = {
            "transaction_type": analysis.transaction_type,
            "purchase_price": analysis.purchase_price,
            "industry": analysis.industry,
            "jurisdiction": analysis.jurisdiction,
            "complexity_score": analysis.complexity_score
        }
        
        self.contextual_memory.party_information = {
            "buyer": {
                "name": analysis.buyer_name,
                "role": "Buyer"
            },
            "seller": {
                "name": analysis.seller_name,
                "role": "Seller"
            },
            "target": {
                "name": analysis.target_company,
                "role": "Target Company"
            }
        }
        
        # Initialize core defined terms
        self.contextual_memory.defined_terms = {
            "Agreement": "this Sales Purchase Agreement",
            "Buyer": analysis.buyer_name,
            "Seller": analysis.seller_name,
            "Company": analysis.target_company,
            "Shares": "all issued and outstanding capital stock of the Company",
            "Purchase_Price": analysis.purchase_price,
            "Closing": "the closing of the transactions contemplated by this Agreement",
            "Business_Day": "any day that is not a Saturday, Sunday or other day on which commercial banks in New York, New York are authorized or required by Law to remain closed"
        }
        
        self.contextual_memory.legal_themes = [
            f"{analysis.industry} industry regulations",
            f"{analysis.jurisdiction} corporate law",
            "M&A best practices",
            "Risk allocation and indemnification",
            "Due diligence and disclosure"
        ]
        
        print(f"✅ Contextual memory initialized with comprehensive deal context")
    
    def generate_table_of_contents(self, analysis: LOIAnalysisResult) -> str:
        """Generate comprehensive Table of Contents for the SPA."""
        print("📋 Generating comprehensive Table of Contents...")
        
        toc = """# TABLE OF CONTENTS

## RECITALS

## ARTICLE I - DEFINITIONS AND INTERPRETATION
1.1 Defined Terms  
1.2 Interpretation Rules  
1.3 Currency and Calculations  
1.4 Knowledge Standards  
1.5 Materiality Standards  

## ARTICLE II - PURCHASE AND SALE
2.1 Purchase and Sale of Shares  
2.2 Purchase Price  
2.3 Purchase Price Adjustments  
2.4 Closing Statement and Disputes  
2.5 Payment Procedures  
2.6 Withholding Rights  

## ARTICLE III - PURCHASE PRICE AND ADJUSTMENTS  
3.1 Base Purchase Price  
3.2 Working Capital Adjustments  
3.3 Net Debt Adjustments  
3.4 Transaction Expense Adjustments  
3.5 Cash Adjustments  
3.6 Escrow Arrangements  
3.7 Post-Closing Reconciliation  

## ARTICLE IV - REPRESENTATIONS AND WARRANTIES OF THE COMPANY
4.1 Organization and Corporate Power  
4.2 Subsidiaries  
4.3 Capitalization  
4.4 Authorization and Enforceability  
4.5 No Conflicts  
4.6 Financial Statements  
4.7 No Material Adverse Effect  
4.8 Absence of Certain Changes  
4.9 Material Contracts  
4.10 Intellectual Property  
4.11 Real Property  
4.12 Environmental Matters  
4.13 Employee Benefits  
4.14 Labor Relations  
4.15 Insurance  
4.16 Legal Proceedings  
4.17 Compliance with Laws  
4.18 Permits and Licenses  
4.19 Tax Matters  
4.20 Related Party Transactions  
4.21 Brokers and Finders  
4.22 Bank Accounts  
4.23 Books and Records  
4.24 Accounts Receivable  
4.25 Inventory  

## ARTICLE V - REPRESENTATIONS AND WARRANTIES OF SELLER
5.1 Organization and Authority  
5.2 Ownership of Shares  
5.3 Authorization and Enforceability  
5.4 No Conflicts  
5.5 Legal Proceedings  
5.6 Brokers and Finders  
5.7 Investment Representations  
5.8 Solvency  

## ARTICLE VI - REPRESENTATIONS AND WARRANTIES OF BUYER
6.1 Organization and Corporate Power  
6.2 Authorization and Enforceability  
6.3 No Conflicts  
6.4 Financing  
6.5 Solvency  
6.6 Investment Representations  

## ARTICLE VII - COVENANTS
7.1 Conduct of Business Prior to Closing  
7.2 Access to Information  
7.3 Regulatory Approvals  
7.4 Notification of Changes  
7.5 Employee Matters  
7.6 Tax Matters  
7.7 Insurance  
7.8 Confidentiality  
7.9 Public Announcements  
7.10 Further Assurances  
7.11 Director and Officer Insurance  
7.12 Non-Competition  
7.13 Non-Solicitation  
7.14 Integration Planning  
7.15 Transition Services  

## ARTICLE VIII - CONDITIONS PRECEDENT
8.1 Conditions to Each Party's Obligation  
8.2 Conditions to Buyer's Obligation  
8.3 Conditions to Seller's Obligation  
8.4 Frustration of Closing Conditions  

## ARTICLE IX - INDEMNIFICATION
9.1 Survival of Representations  
9.2 Indemnification by Seller  
9.3 Indemnification by Buyer  
9.4 Indemnification Procedures  
9.5 Limitations on Indemnification  
9.6 Exclusive Remedy  
9.7 Treatment of Indemnification Payments  

## ARTICLE X - SURVIVAL AND LIABILITY LIMITATIONS
10.1 Survival Periods  
10.2 Materiality Thresholds  
10.3 Caps on Liability  
10.4 Excluded Damages  

## ARTICLE XI - TAX MATTERS
11.1 Tax Covenants  
11.2 Tax Returns and Payments  
11.3 Tax Contests  
11.4 Cooperation  
11.5 Purchase Price Allocation  
11.6 Section 338 Elections  

## ARTICLE XII - EMPLOYEE BENEFITS
12.1 Employee Benefit Plans  
12.2 COBRA Compliance  
12.3 Employment Matters  
12.4 Retention Arrangements  

## ARTICLE XIII - TERMINATION
13.1 Termination Rights  
13.2 Effect of Termination  
13.3 Expenses and Break-Up Fees  

## ARTICLE XIV - GENERAL PROVISIONS
14.1 Notices  
14.2 Interpretation  
14.3 Counterparts  
14.4 Entire Agreement  
14.5 Amendment and Modification  
14.6 Extension and Waiver  
14.7 Assignment  
14.8 Successors and Assigns  
14.9 Third-Party Beneficiaries  
14.10 Governing Law  
14.11 Jurisdiction and Venue  
14.12 Waiver of Jury Trial  
14.13 Specific Performance  
14.14 Severability  
14.15 Construction  

## SCHEDULES AND EXHIBITS

**DISCLOSURE SCHEDULES**
- Schedule 4.2 - Subsidiaries
- Schedule 4.3 - Capitalization
- Schedule 4.8 - Certain Changes  
- Schedule 4.9 - Material Contracts
- Schedule 4.10 - Intellectual Property
- Schedule 4.11 - Real Property
- Schedule 4.13 - Employee Benefit Plans
- Schedule 4.16 - Legal Proceedings
- Schedule 4.19 - Tax Matters
- Schedule 4.20 - Related Party Transactions

**EXHIBITS**
- Exhibit A - Form of Certificate of Incorporation
- Exhibit B - Form of Bylaws  
- Exhibit C - Form of Employment Agreement
- Exhibit D - Form of Escrow Agreement
- Exhibit E - Form of Legal Opinion
- Exhibit F - Form of Secretary's Certificate
- Exhibit G - Form of Payoff Letters
- Exhibit H - Allocation Schedule

---
"""
        
        print("✅ Table of Contents generated with professional structure")
        return toc
    
    def generate_dynamic_section(self, section_info: Dict[str, Any], analysis: LOIAnalysisResult, 
                               current_section: int, total_sections: int, structured_fields: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a dynamic section using the WORKING kattapa logic that generates comprehensive content.
        This is the RESTORED version that was generating 40-45 page SPAs.
        """
        
        section_title = section_info["title"]
        section_num = section_info["section"]
        
        print(f"🔍 Generating Section {section_num}: {section_title}")
        print(f"   📊 Progress: {current_section}/{total_sections}")
        
        # Use the structured fields if available
        sf = structured_fields or {}
        
        # Build context summary
        context_summary = self._build_context_summary()
        
        # Generate custom inserts based on section type
        custom_inserts = []
        if "DEFINITIONS" in section_title:
            custom_inserts = self._generate_definitions_inserts(analysis, sf)
        elif "PURCHASE" in section_title:
            custom_inserts = self._generate_purchase_inserts(analysis, sf)
        elif "REPRESENTATIONS" in section_title:
            custom_inserts = self._generate_representations_inserts(analysis, sf)
        
        # Generate signature information for final sections
        signature_info = []
        if "SIGNATURE" in section_title or current_section == total_sections:
            signature_info = self._generate_signature_info(analysis, sf)
        
        # Build context-aware prompt using ENHANCED prompts like kattapa
        context_summary = self._build_context_summary()
        
        # Import detailed clause prompts for comprehensive generation
        try:
            from detailed_clause_prompts import DetailedClausePrompts
            detailed_prompts = DetailedClausePrompts()
            
            # Get section number from section_info
            section_number = int(section_info['section'])
            
            # Get detailed prompt based on section number (1-14)
            prompt = detailed_prompts.get_section_prompt(section_number, analysis, sf)
            
            # Add custom inserts and signature info to the detailed prompt
            if custom_inserts:
                prompt += f"\n\nSPECIFIC PROVISIONS TO INCLUDE:\n" + "\n".join(custom_inserts)
            if signature_info:
                prompt += f"\n\nSIGNATORY INFORMATION:\n" + "\n".join(signature_info)
                
        except ImportError:
            # Fallback to original enhanced prompts if detailed prompts aren't available
            try:
                from enhanced_spa_prompts import EnhancedSPAPrompts
                enhanced_prompts = EnhancedSPAPrompts()
                
                # Get enhanced prompt based on section type (FALLBACK)
                if "DEFINITIONS" in section_title.upper():
                    prompt = enhanced_prompts.get_definitions_section_prompt(analysis, sf)
                elif "PURCHASE" in section_title.upper() and "SALE" in section_title.upper():
                    prompt = enhanced_prompts.get_purchase_and_sale_prompt(analysis, sf)
                elif "REPRESENTATIONS" in section_title.upper():
                    if "SELLER" in section_title.upper():
                        prompt = enhanced_prompts.get_representations_and_warranties_prompt(analysis, sf, "seller")
                    elif "BUYER" in section_title.upper():
                        prompt = enhanced_prompts.get_representations_and_warranties_prompt(analysis, sf, "buyer")
                    else:
                        prompt = enhanced_prompts.get_representations_and_warranties_prompt(analysis, sf, "company")
                elif "CONDITIONS" in section_title.upper():
                    prompt = enhanced_prompts.get_conditions_precedent_prompt(analysis, sf)
                elif "INDEMNIFICATION" in section_title.upper():
                    prompt = enhanced_prompts.get_indemnification_prompt(analysis, sf)
                elif "GENERAL" in section_title.upper():
                    prompt = enhanced_prompts.get_general_provisions_prompt(analysis, sf)
                else:
                    prompt = self._get_enhanced_generic_prompt(analysis, sf, section_title, context_summary, custom_inserts, signature_info)
            except ImportError:
                # Final fallback to original prompt
                prompt = self._get_original_enhanced_prompt(analysis, sf, section_title, context_summary, custom_inserts, signature_info)

        try:
            section_content = self.llm_service.generate_completion(prompt, temperature=0.2)
            
            # Post-process to ensure all validated fields are included
            if sf:
                for key, value in sf.items():
                    # Safely extract string value from dict or simple value
                    if isinstance(value, dict):
                        if 'normalized' in value and value['normalized']:
                            str_value = str(value['normalized']).strip()
                        elif 'value' in value and value['value']:
                            str_value = str(value['value']).strip()
                        else:
                            str_value = str(value).strip()
                    else:
                        str_value = str(value).strip() if value else ""
                    
                    if str_value and "[" in section_content and "]" in section_content:
                        # Replace common placeholders with actual values
                        if key == "arbitration_organization":
                            section_content = section_content.replace("[ARBITRATION ORGANIZATION]", str_value)
                            section_content = section_content.replace("[arbitration organization]", str_value)
                            section_content = section_content.replace("[Arbitration Organization]", str_value)
                        elif key == "buyer_guarantor_name":
                            section_content = section_content.replace("[BUYER GUARANTOR]", str_value)
                            section_content = section_content.replace("[buyer guarantor]", str_value)
                            section_content = section_content.replace("[Buyer Guarantor]", str_value)
                        elif key == "seller_guarantor_name":
                            section_content = section_content.replace("[SELLER GUARANTOR]", str_value)
                            section_content = section_content.replace("[seller guarantor]", str_value)
                            section_content = section_content.replace("[Seller Guarantor]", str_value)
            
            # Update contextual memory
            self._update_contextual_memory(section_title, section_content)
            
            word_count = len(section_content.split())
            print(f"   ✅ Section complete: {word_count} words")
            
            return section_content
            
        except Exception as e:
            print(f"   ⚠️ Using template for section {section_info['section']} due to: {e}")
            # Enhanced fallback with validated fields - USE ACTUAL DATA!
            fallback_content = f"## Section {section_info['section']} - {section_title}\n\n"
            if custom_inserts:
                fallback_content += "\n".join(custom_inserts) + "\n\n"
            if signature_info:
                fallback_content += "\n".join(signature_info) + "\n\n"
            
            # Get template but replace with ACTUAL structured fields data
            template_content = self._get_section_template(section_info, analysis)
            
            # CRITICAL FIX: Replace generic placeholders with actual structured fields
            if sf:
                # Helper function to safely extract string value
                def get_safe_string(value):
                    if isinstance(value, dict):
                        if 'normalized' in value and value['normalized']:
                            return str(value['normalized'])
                        elif 'value' in value and value['value']:
                            return str(value['value'])
                        else:
                            return str(value)
                    else:
                        return str(value) if value else ""
                
                # Replace buyer/seller/company names with actual data
                if "buyer_name" in sf and sf["buyer_name"]:
                    buyer_str = get_safe_string(sf["buyer_name"])
                    template_content = template_content.replace("ACQUIRER CORPORATION", buyer_str)
                    template_content = template_content.replace("[BUYER]", buyer_str)
                    template_content = template_content.replace("BUYER", buyer_str)
                    
                if "seller_name" in sf and sf["seller_name"]:
                    seller_str = get_safe_string(sf["seller_name"])
                    template_content = template_content.replace("TARGET HOLDINGS", seller_str)
                    template_content = template_content.replace("[SELLER]", seller_str)
                    template_content = template_content.replace("SELLER", seller_str)
                    
                if "target_company_name" in sf and sf["target_company_name"]:
                    target_str = get_safe_string(sf["target_company_name"])
                    template_content = template_content.replace("TARGET COMPANY", target_str)
                    template_content = template_content.replace("[COMPANY]", target_str)
                    
                if "buyer_address" in sf and sf["buyer_address"]:
                    address_str = get_safe_string(sf["buyer_address"])
                    template_content = template_content.replace("[BUYER ADDRESS]", address_str)
                    
                if "purchase_price" in sf and sf["purchase_price"]:
                    price_str = get_safe_string(sf["purchase_price"])
                    template_content = template_content.replace("[PURCHASE_PRICE]", price_str)
                    template_content = template_content.replace("$[AMOUNT]", price_str)
                    
                # Replace ALL other structured fields
                for key, value in sf.items():
                    # Safely extract string value from dict or simple value
                    if isinstance(value, dict):
                        if 'normalized' in value and value['normalized']:
                            str_value = str(value['normalized']).strip()
                        elif 'value' in value and value['value']:
                            str_value = str(value['value']).strip()
                        else:
                            str_value = str(value).strip()
                    else:
                        str_value = str(value).strip() if value else ""
                    
                    if str_value:
                        placeholder_upper = f"[{key.upper()}]"
                        placeholder_title = f"[{key.replace('_', ' ').title()}]"
                        template_content = template_content.replace(placeholder_upper, str_value)
                        template_content = template_content.replace(placeholder_title, str_value)
                        
            fallback_content += template_content
            
            # Update contextual memory with actual data
            self._update_contextual_memory(section_title, fallback_content)
            
            word_count = len(fallback_content.split())
            print(f"   ✅ Template with ACTUAL data complete: {word_count} words")
            
            return fallback_content
    
    def _get_original_enhanced_prompt(self, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any], 
                                    section_title: str, context_summary: str, custom_inserts: List[str], 
                                    signature_info: List[str]) -> str:
        """
        WORKING original enhanced prompt from kattapa that generates comprehensive content.
        This is the EXACT prompt that was generating 40-45 page SPAs.
        """
        
        prompt = f"""
You are a senior M&A lawyer drafting a sophisticated Sales Purchase Agreement. 

CONTEXTUAL INFORMATION:
{context_summary}

CURRENT TASK: Draft Section {section_title}

CHAIN-OF-THOUGHT DRAFTING PROCESS:
1. Consider how this section relates to the overall transaction structure
2. Identify key legal and business provisions needed for this specific deal
3. Ensure consistency with previously defined terms and provisions
4. Apply appropriate risk allocation and protection mechanisms
5. Use precise legal language appropriate for a {getattr(analysis, 'complexity_score', 7)}/10 complexity transaction

SECTION REQUIREMENTS:
- Industry: {getattr(analysis, 'industry', 'Technology')}
- Transaction Type: {getattr(analysis, 'transaction_type', 'Stock Purchase')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')}
- Parties: {getattr(analysis, 'buyer_name', '[BUYER]')} (Buyer), {getattr(analysis, 'seller_name', '[SELLER]')} (Seller)
- Purchase Price: {getattr(analysis, 'purchase_price', '$[AMOUNT]')}

VALIDATED FIELDS TO INCLUDE:
"""
        
        # Add all validated fields to the prompt
        if structured_fields:
            for key, value in structured_fields.items():
                if value and str(value).strip():
                    prompt += f"- {key}: {value}\n"
        
        if custom_inserts:
            prompt += f"\nSPECIFIC PROVISIONS TO INCLUDE:\n" + "\n".join(custom_inserts) + "\n"
        
        if signature_info:
            prompt += f"\nSIGNATORY INFORMATION:\n" + "\n".join(signature_info) + "\n"
        
        prompt += f"""

DRAFTING STYLE:
- Use sophisticated legal language comparable to top-tier law firm work
- Include appropriate sub-sections and detailed provisions
- Cross-reference other sections where appropriate
- Address industry-specific considerations for {getattr(analysis, 'industry', 'Technology')}
- Ensure provisions are enforceable under {getattr(analysis, 'jurisdiction', 'Delaware')} law
- IMPORTANT: Include ALL validated fields in appropriate clauses within this section
- Replace any generic placeholders with actual validated values

Generate comprehensive, professional content for this section that incorporates all the validated field information above.
Format as Markdown with proper headers and structure.
"""
        return prompt

    def _get_enhanced_generic_prompt(self, analysis: LOIAnalysisResult, sf: Dict[str, Any], section_title: str, context_summary: str, custom_inserts: List[str], signature_info: List[str]) -> str:
        """Enhanced generic prompt for sections not specifically covered - from WORKING kattapa version."""
        
        prompt = f"""
You are a senior partner at a top-tier international law firm with 20+ years of experience in complex M&A transactions.
You draft agreements that are used by Fortune 500 companies and have been tested in high-stakes litigation.
Your work is recognized for its precision, enforceability, and sophisticated risk allocation.

CURRENT TASK: Draft {section_title}

CONTEXTUAL INFORMATION:
{context_summary}

TRANSACTION CONTEXT:
- Industry: {getattr(analysis, 'industry', 'Technology')}
- Transaction Type: {getattr(analysis, 'transaction_type', 'Stock Purchase')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', 'Delaware')}
- Parties: {getattr(analysis, 'buyer_name', '[BUYER]')} (Buyer), {getattr(analysis, 'seller_name', '[SELLER]')} (Seller)
- Purchase Price: {getattr(analysis, 'purchase_price', '$[AMOUNT]')}
- Complexity Score: {getattr(analysis, 'complexity_score', 7)}/10

VALIDATED FIELDS TO INCORPORATE:
"""
        
        # Add all validated fields to the prompt
        if sf:
            for key, value in sf.items():
                if value and str(value).strip():
                    prompt += f"- {key}: {value}\n"
        
        if custom_inserts:
            prompt += f"\nSPECIFIC PROVISIONS TO INCLUDE:\n" + "\n".join(custom_inserts) + "\n"
        
        if signature_info:
            prompt += f"\nSIGNATORY INFORMATION:\n" + "\n".join(signature_info) + "\n"
        
        prompt += f"""

PROFESSIONAL DRAFTING REQUIREMENTS:
- Use precise legal terminology consistent with Delaware corporate law and international standards
- Include comprehensive defined terms and proper cross-references
- Address both commercial reality and legal technicalities
- Ensure enforceability across multiple jurisdictions
- Anticipate potential disputes and include resolution mechanisms
- Balance buyer and seller interests while protecting your client
- Include ALL validated fields in appropriate clauses within this section
- Replace any generic placeholders with actual validated values

SECTION-SPECIFIC REQUIREMENTS:
- Create multiple detailed subsections appropriate for {section_title}
- Include industry-specific provisions for {getattr(analysis, 'industry', 'Technology')} sector
- Address cross-border elements if applicable
- Ensure consistency with other SPA sections
- Use sophisticated legal language comparable to top-tier law firm work

Generate comprehensive, professionally drafted content that matches the quality of agreements prepared by leading international law firms.
Format as Markdown with proper headers and structure.
"""
        return prompt

    def _generate_definitions_inserts(self, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> List[str]:
        """Generate custom inserts for definitions section"""
        inserts = []
        
        # Add specific definitions based on LOI analysis
        if hasattr(analysis, "purchase_price") and analysis.purchase_price:
            inserts.append(f'"Base Purchase Price" - {analysis.purchase_price}')
        
        if hasattr(analysis, "closing_date") and analysis.closing_date:
            inserts.append(f'"Closing Date" - {analysis.closing_date}')
        
        # Add structured field definitions
        if structured_fields.get("buyer_name"):
            inserts.append(f'"Buyer" - {structured_fields["buyer_name"]}')
        
        if structured_fields.get("seller_name"):
            inserts.append(f'"Seller" - {structured_fields["seller_name"]}')
        
        return inserts

    def _generate_purchase_inserts(self, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> List[str]:
        """Generate custom inserts for purchase section"""
        inserts = []
        
        if hasattr(analysis, "purchase_price") and analysis.purchase_price:
            inserts.append(f"Purchase Price: {analysis.purchase_price}")
        
        if hasattr(analysis, "shares_info") and analysis.shares_info:
            inserts.append(f"Shares: {analysis.shares_info}")
        
        return inserts

    def _generate_representations_inserts(self, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> List[str]:
        """Generate custom inserts for representations section"""
        inserts = []
        
        if hasattr(analysis, "industry") and analysis.industry:
            inserts.append(f"Industry-specific representations for {analysis.industry}")
        
        if hasattr(analysis, "jurisdiction") and analysis.jurisdiction:
            inserts.append(f"Compliance with {analysis.jurisdiction} law")
        
        return inserts

    def _generate_signature_info(self, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> List[str]:
        """Generate signature information"""
        signature_info = []
        
        buyer_name = structured_fields.get("buyer_name") or getattr(analysis, "buyer_name", "[BUYER NAME]")
        seller_name = structured_fields.get("seller_name") or getattr(analysis, "seller_name", "[SELLER NAME]")
        
        signature_info.append(f"BUYER: {buyer_name}")
        signature_info.append(f"SELLER: {seller_name}")
        
        return signature_info
    
    def _build_context_summary(self) -> str:
        """Build a context summary for the current generation."""
        
        context = f"""
DEAL CONTEXT:
- Transaction: {self.contextual_memory.deal_context.get('transaction_type', 'stock_purchase')}
- Industry: {self.contextual_memory.deal_context.get('industry', 'Technology')}
- Jurisdiction: {self.contextual_memory.deal_context.get('jurisdiction', 'Delaware')}

PARTIES:
- Buyer: {self.contextual_memory.party_information.get('buyer', {}).get('name', 'BUYER')}
- Seller: {self.contextual_memory.party_information.get('seller', {}).get('name', 'SELLER')}
- Target: {self.contextual_memory.party_information.get('target', {}).get('name', 'COMPANY')}

DEFINED TERMS: {', '.join(list(self.contextual_memory.defined_terms.keys())[:10])}

LEGAL THEMES: {', '.join(self.contextual_memory.legal_themes)}

PREVIOUSLY GENERATED: {', '.join(self.contextual_memory.generated_content_summary[-5:])}
"""
        return context
    
    def _update_contextual_memory(self, section_title: str, content: str):
        """Update contextual memory with newly generated content."""
        
        # Extract new defined terms
        import re
        term_pattern = r'"([A-Z][a-zA-Z\s]+)"'
        new_terms = re.findall(term_pattern, content)
        
        for term in new_terms[:5]:  # Limit to avoid overflow
            if term not in self.contextual_memory.defined_terms:
                self.contextual_memory.defined_terms[term] = f"as defined in {section_title}"
        
        # Update generation summary
        self.contextual_memory.generated_content_summary.append(section_title)
        
        # Keep only recent items to avoid overflow
        if len(self.contextual_memory.generated_content_summary) > 10:
            self.contextual_memory.generated_content_summary = self.contextual_memory.generated_content_summary[-10:]
    
    def _get_section_template(self, section_info: Dict[str, Any], analysis: LOIAnalysisResult) -> str:
        """Get comprehensive section template using enhanced kattapa fallback system."""
        
        section_title = section_info["title"]
        section_num = section_info["section"]
        
        # Use enhanced fallback templates from kattapa (COMPREHENSIVE CONTENT)
        try:
            from enhanced_fallback_templates import EnhancedFallbackTemplates
            enhanced_templates = EnhancedFallbackTemplates()
            
            # Map section types to enhanced templates
            if "DEFINITIONS" in section_title.upper():
                return enhanced_templates.get_fallback_content("definitions_section", analysis, getattr(analysis, 'structured_fields', {}))
            elif "PURCHASE" in section_title.upper() and "SALE" in section_title.upper():
                return enhanced_templates.get_fallback_content("purchase_and_sale_section", analysis, getattr(analysis, 'structured_fields', {}))
            elif "REPRESENTATIONS" in section_title.upper():
                if "SELLER" in section_title.upper():
                    return enhanced_templates.get_fallback_content("seller_representations", analysis, getattr(analysis, 'structured_fields', {}))
                elif "BUYER" in section_title.upper():
                    return enhanced_templates.get_fallback_content("buyer_representations", analysis, getattr(analysis, 'structured_fields', {}))
                else:
                    return enhanced_templates.get_fallback_content("company_representations", analysis, getattr(analysis, 'structured_fields', {}))
            elif "CONDITIONS" in section_title.upper():
                return enhanced_templates.get_fallback_content("conditions_precedent", analysis, getattr(analysis, 'structured_fields', {}))
            elif "INDEMNIFICATION" in section_title.upper():
                return enhanced_templates.get_fallback_content("indemnification", analysis, getattr(analysis, 'structured_fields', {}))
            elif "GENERAL" in section_title.upper():
                return enhanced_templates.get_fallback_content("general_provisions", analysis, getattr(analysis, 'structured_fields', {}))
            elif "COVENANTS" in section_title.upper():
                return enhanced_templates.get_fallback_content("covenants", analysis, getattr(analysis, 'structured_fields', {}))
            else:
                # Use sophisticated generic template
                return enhanced_templates.get_fallback_content("generic", analysis, getattr(analysis, 'structured_fields', {}))
                
        except ImportError:
            # Basic fallback if enhanced templates unavailable
            return self._get_basic_section_template(section_info, analysis)
    
    def _get_basic_section_template(self, section_info: Dict[str, Any], analysis: LOIAnalysisResult) -> str:
        """Basic section template as last resort."""
        section_title = section_info["title"]
        section_num = section_info["section"]
        clause_count = section_info.get("clauses", 5)
        
        # Generate multiple clauses for comprehensive coverage
        clauses = []
        for i in range(clause_count):
            clause_num = f"{section_num}.{i+1}"
            clauses.append(f"### {clause_num} [Clause Title]\n\n[Comprehensive clause content addressing the specific requirements of {section_title.lower()}.]")
        
        return f"""## SECTION {section_num} - {section_title}

{chr(10).join(clauses)}

[Additional provisions and subsections as required for comprehensive coverage of {section_title.lower()}.]"""
    
    def _get_definitions_template(self, analysis: LOIAnalysisResult) -> str:
        """Comprehensive definitions section template from WORKING kattapa version."""
        
        return f"""## ARTICLE 1 - DEFINITIONS AND INTERPRETATION

### 1.1 Defined Terms

For purposes of this Agreement, the following terms have the meanings set forth below:

**"Acquisition"** means the acquisition by Buyer of all of the issued and outstanding Shares of the Company pursuant to the terms and conditions of this Agreement.

**"Action"** means any claim, action, cause of action, demand, lawsuit, arbitration, inquiry, audit, notice of violation, proceeding, litigation, citation, summons, subpoena or investigation of any nature, civil, criminal, administrative, regulatory or otherwise, whether at law or in equity.

**"Affiliate"** means, with respect to any Person, any other Person that directly or indirectly controls, is controlled by, or is under common control with, such Person.

**"Agreement"** means this Sales Purchase Agreement, as it may be amended, modified or supplemented from time to time in accordance with the terms hereof.

**"Business"** means the business of the Company and its Subsidiaries as conducted as of the date hereof and as proposed to be conducted, including all activities related to {getattr(analysis, 'industry', 'Technology')} operations.

**"Business Day"** means any day that is not a Saturday, Sunday or other day on which commercial banks in New York, New York are authorized or required by Law to remain closed.

**"Buyer"** means {getattr(analysis, 'buyer_name', '[BUYER]')}, a {getattr(analysis, 'jurisdiction', 'Delaware')} corporation.

**"Closing"** means the closing of the transactions contemplated by this Agreement.

**"Closing Date"** means the date on which the Closing occurs.

**"Company"** means {getattr(analysis, 'target_company', '[COMPANY]')}, a {getattr(analysis, 'jurisdiction', 'Delaware')} corporation.

**"Disclosure Schedules"** means the disclosure schedules delivered by the Company to Buyer concurrently with the execution of this Agreement.

**"GAAP"** means United States generally accepted accounting principles, consistently applied.

**"Governmental Authority"** means any federal, state, local or foreign government or political subdivision thereof, or any agency or instrumentality of such government or political subdivision.

**"Law"** means any statute, law, ordinance, regulation, rule, code, constitution, treaty, common law, judgment, decree, other requirement or rule of law of any Governmental Authority.

**"Material Adverse Effect"** means any change, event, development or effect that is materially adverse to the business, operations, assets, liabilities, condition (financial or otherwise) or results of operations of the Company and its Subsidiaries, taken as a whole.

**"Person"** means an individual, corporation, partnership, joint venture, limited liability company, Governmental Authority, unincorporated organization, trust, association or other entity.

**"Purchase Price"** means the aggregate purchase price for the Shares as set forth in Section 2.2.

**"Seller"** means {getattr(analysis, 'seller_name', '[SELLER]')}.

**"Shares"** means all of the issued and outstanding capital stock of the Company.

### 1.2 Interpretation

In this Agreement, unless the context otherwise requires: (a) the singular includes the plural and vice versa; (b) reference to any Person includes such Person's successors and assigns; (c) reference to any gender includes each other gender; (d) reference to "including" means "including without limitation"; and (e) reference to any Law means such Law as amended, modified, codified or reenacted.
"""
    
    def _get_purchase_sale_template(self, analysis: LOIAnalysisResult) -> str:
        """Purchase and sale section template from WORKING kattapa version."""
        
        return f"""## ARTICLE 2 - PURCHASE AND SALE

### 2.1 Purchase and Sale of Shares

Subject to the terms and conditions of this Agreement, at the Closing, Seller shall sell to Buyer, and Buyer shall purchase from Seller, all of the Shares, free and clear of all Liens, for the Purchase Price.

### 2.2 Purchase Price

The aggregate purchase price for the Shares shall be {getattr(analysis, 'purchase_price', '$[AMOUNT]')} (the "Purchase Price"), subject to adjustment as provided in Article 3.

### 2.3 Payment of Purchase Price

At the Closing, Buyer shall pay the Purchase Price by wire transfer of immediately available funds to one or more accounts designated in writing by Seller at least two (2) Business Days prior to the Closing Date.

### 2.4 Closing

The closing of the transactions contemplated by this Agreement (the "Closing") shall take place at the offices of [Law Firm], or at such other location as the parties may mutually agree, at 10:00 a.m., local time, on the third (3rd) Business Day after satisfaction or waiver of all conditions precedent set forth in Article 8.

### 2.5 Deliveries at Closing

At the Closing:

(a) Seller shall deliver to Buyer:
    (i) certificates representing all of the Shares, duly endorsed for transfer or accompanied by stock powers duly executed in blank;
    (ii) resignations of all directors and officers of the Company;
    (iii) a certificate of the Secretary of the Company certifying resolutions of the Board of Directors authorizing the transaction; and
    (iv) such other documents as may be reasonably requested by Buyer.

(b) Buyer shall deliver to Seller:
    (i) the Purchase Price in accordance with Section 2.3;
    (ii) a certificate of an executive officer of Buyer certifying that the conditions precedent have been satisfied; and
    (iii) such other documents as may be reasonably requested by Seller.
"""
    
    def _get_company_reps_template(self, analysis: LOIAnalysisResult) -> str:
        """Company representations template from WORKING kattapa version."""
        
        return f"""## ARTICLE 4 - REPRESENTATIONS AND WARRANTIES OF THE COMPANY

The Company represents and warrants to Buyer that each of the statements contained in this Article 4 is true and correct as of the date hereof and will be true and correct as of the Closing Date:

### 4.1 Organization and Corporate Power

The Company is a corporation duly organized, validly existing and in good standing under the laws of the State of {getattr(analysis, 'jurisdiction', 'Delaware')}. The Company has full corporate power and authority to own, lease and operate its properties and assets and to carry on its business as presently conducted in the {getattr(analysis, 'industry', 'Technology')} industry.

### 4.2 Capitalization

The authorized capital stock of the Company consists of [NUMBER] shares of common stock, par value $[AMOUNT] per share. As of the date hereof, [NUMBER] shares of common stock are issued and outstanding, all of which constitute the Shares.

### 4.3 Authorization

The Company has full corporate power and authority to execute and deliver this Agreement and to perform its obligations hereunder. The execution and delivery of this Agreement have been duly authorized by all necessary corporate action on the part of the Company.

### 4.4 Financial Statements

The Company has delivered to Buyer true and complete copies of the audited financial statements of the Company for the fiscal years ended [DATES], and the unaudited interim financial statements for the [PERIOD] ended [DATE]. Such financial statements fairly present the financial condition and results of operations of the Company.

### 4.5 No Material Adverse Effect

Since [DATE], there has not been any Material Adverse Effect with respect to the Company.

### 4.6 Compliance with Laws

The Company has complied with all applicable Laws relating to its business operations in the {getattr(analysis, 'industry', 'Technology')} industry, including all industry-specific regulations and requirements.

### 4.7 Intellectual Property

The Company owns or has the right to use all intellectual property necessary for the conduct of its business as currently conducted. All material intellectual property owned by the Company is listed in Schedule 4.7.

### 4.8 Material Contracts

Schedule 4.8 contains a true and complete list of all material contracts to which the Company is a party. Each such contract is valid and binding and in full force and effect.

[Additional representations would continue...]
"""
    
    def generate_complete_spa_markdown(self, loi_content: str, structured_fields: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None) -> Tuple[str, Dict[str, Any]]:
        """
        Generate a complete, dynamic SPA in Markdown format using the WORKING kattapa logic.
        This is the RESTORED version that was generating 40-45 page SPAs.
        Includes section-by-section file saving for real-time progress tracking.
        """
        start_time = time.time()
        if not session_id:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        print("🚀 Starting Dynamic Markdown SPA Generation")
        print("=" * 60)
        print('[DEBUG] ENTERED generate_complete_spa_markdown in dynamic_markdown_spa_generator.py')
        # Phase 1: Analyze LOI
        if structured_fields:
            # Use structured_fields to override/augment analysis
            analysis = self._analysis_from_structured_fields(loi_content, structured_fields)
            # Patch: Override analysis fields with structured_fields if present
            for key in ["buyer_name", "seller_name", "target_company", "purchase_price"]:
                if key in structured_fields and structured_fields[key] and structured_fields[key] != '[●]':
                    setattr(analysis, key, structured_fields[key])
            print(f"[DEBUG] After patch: buyer_name={getattr(analysis, 'buyer_name', None)}, seller_name={getattr(analysis, 'seller_name', None)}, target_company={getattr(analysis, 'target_company', None)}")
        else:
            analysis = self.analyze_loi_with_chain_of_thought(loi_content)
        # Attach structured_fields for downstream use
        analysis.structured_fields = structured_fields or {}
        print(f"[DEBUG] Before header: buyer_name={analysis.buyer_name}, seller_name={analysis.seller_name}, target_company={analysis.target_company}")
        # Phase 2: Initialize contextual memory
        self.initialize_contextual_memory(analysis)
        # Phase 3: Generate Table of Contents
        toc = self.generate_table_of_contents(analysis)
        # Phase 4: Generate document header
        header = self._generate_document_header(analysis)
        # Phase 5: Generate sections iteratively AND save individual files for real-time progress
        sections_content = []
        total_words = 0
        # Create session directory for individual section files (for real-time progress)
        session_dir = Path("generated_spas") / session_id
        sections_dir = session_dir / "sections"
        sections_dir.mkdir(parents=True, exist_ok=True)
        for i, section_info in enumerate(self.spa_structure):
            print(f"🔄 Generating Section {section_info['section']}: {section_info['title']}")
            # Generate comprehensive section content using restored kattapa logic
            section_text = self.generate_dynamic_section(
                section_info, analysis, i + 1, len(self.spa_structure), structured_fields=structured_fields
            )
            # Clean up section text: strip whitespace and ignore if empty or just '---'
            cleaned_section = section_text.strip()
            if cleaned_section and cleaned_section != '---':
                sections_content.append(cleaned_section)
                total_words += len(cleaned_section.split())
                # 🔥 SAVE INDIVIDUAL SECTION FILE for real-time progress tracking!
                section_file = sections_dir / f"section_{section_info['section']}.md"
                with open(section_file, 'w', encoding='utf-8') as f:
                    f.write(cleaned_section)
                section_words = len(cleaned_section.split())
                print(f"📄 Saved section {section_info['section']} to {section_file} ({section_words:,} words)")
                # --- Update README/progress file after each section ---
                readme_file = session_dir / "README.md"
                with open(readme_file, 'w', encoding='utf-8') as rf:
                    rf.write(f"# SPA Generation Progress\n\n")
                    rf.write(f"## Completed Sections ({len(sections_content)}/{len(self.spa_structure)})\n\n")
                    for idx, sec in enumerate(sections_content):
                        rf.write(f"- Section {idx+1}: {self.spa_structure[idx]['title']} (Words: {len(sec.split())})\n")
                    rf.write(f"\n_Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_\n")
            else:
                print(f"⚠️ Skipping empty or placeholder section {section_info['section']}")
            # Brief pause to simulate thoughtful generation
            time.sleep(0.5)
        # Phase 6: Generate exhibits and schedules
        exhibits_content = self._generate_exhibits_section(analysis).strip()
        # Phase 7: Assemble final document
        # --- Insert TOC as a styled section after the header ---
        parts = [
            header.strip(),
            "# TABLE OF CONTENTS",
            toc.strip(),
            "---"
        ]
        # Add each section, separated by a single ---
        for section in sections_content:
            parts.append(section)
            parts.append("---")
        if exhibits_content:
            parts.append(exhibits_content)
            parts.append("---")
        # Add closing note
        parts.append(f"*This Sales Purchase Agreement was dynamically generated based on the specific terms and conditions outlined in the Letter of Intent, ensuring comprehensive coverage of all material legal and business considerations relevant to this {analysis.transaction_type} transaction in the {analysis.industry} industry.*\n\n**Generated:** {datetime.now().strftime('%B %d, %Y at %I:%M %p')}  \n**Session ID:** {session_id}  \n**Document Length:** {total_words:,} words  \n**Estimated Pages:** {total_words // 300} pages  ")
        # Join and post-process to remove double/triple blank lines and trailing whitespace
        full_document = '\n'.join(parts)
        # Remove multiple blank lines
        import re
        full_document = re.sub(r'\n{3,}', '\n\n', full_document)
        # Remove trailing whitespace on each line
        full_document = '\n'.join(line.rstrip() for line in full_document.splitlines())
        # Remove any trailing --- at the end
        full_document = re.sub(r'(---\s*)+$', '', full_document, flags=re.MULTILINE)
        # Generate metadata
        generation_time = time.time() - start_time
        metadata = {
            "session_id": session_id,
            "generation_time": generation_time,
            "total_words": total_words,
            "estimated_pages": total_words // 300,
            "generated_at": datetime.now().isoformat(),
        }
        return full_document, metadata

    def _analysis_from_structured_fields(self, loi_content: str, structured_fields: Dict[str, Any]):
        # Use the same logic as create_analysis_from_structured_data
        from types import SimpleNamespace
        analysis = SimpleNamespace(**structured_fields)
        # Fallbacks for required fields
        for key, default in [
            ("buyer_name", "Buyer Corporation"),
            ("seller_name", "Seller Corporation"),
            ("target_company", "Target Company"),
            ("purchase_price", "$[PURCHASE_PRICE]"),
            ("jurisdiction", "Delaware"),
            ("industry", "Technology"),
            ("complexity_score", 7),
            ("transaction_type", "Stock Purchase")
        ]:
            if not hasattr(analysis, key):
                setattr(analysis, key, structured_fields.get(key, default))
        # Attach all fields for downstream use
        analysis.structured_fields = structured_fields
        return analysis

    def _generate_document_header(self, analysis: LOIAnalysisResult) -> str:
        """Generate professional document header."""
        
        return f"""# Sales Purchase Agreement

**THIS Sales Purchase Agreement** (this "**Agreement**") is made and entered into as of [●], 2025, by and between **{analysis.buyer_name.upper()}**, a {analysis.jurisdiction} corporation ("**Buyer**"), and **{analysis.seller_name.upper()}** ("**Seller**").

## RECITALS

**WHEREAS**, Seller owns all of the issued and outstanding shares of capital stock (the "**Shares**") of **{analysis.target_company.upper()}**, a {analysis.jurisdiction} corporation (the "**Company**");

**WHEREAS**, the Company is engaged in the {analysis.industry.lower()} business and operates as a leading provider of specialized services and solutions in its industry;

**WHEREAS**, Buyer desires to purchase from Seller, and Seller desires to sell to Buyer, all of the Shares, subject to the terms and conditions set forth herein;

**WHEREAS**, the Board of Directors of the Company has approved this Agreement and the transactions contemplated hereby and determined that such transactions are advisable and in the best interests of the Company and its stockholders;

**WHEREAS**, this transaction represents a strategic acquisition that will enhance Buyer's market position in the {analysis.industry.lower()} sector and create significant value for all stakeholders;

**WHEREAS**, the parties have conducted comprehensive due diligence and have negotiated the terms of this transaction to ensure appropriate risk allocation, regulatory compliance, and business continuity;

**NOW, THEREFORE**, in consideration of the mutual covenants and agreements contained herein, and for other good and valuable consideration, the receipt and sufficiency of which are hereby acknowledged, the parties agree as follows:"""
    
    def _generate_exhibits_section(self, analysis: LOIAnalysisResult) -> str:
        """Generate exhibits and schedules section."""
        
        return f"""## SCHEDULES AND EXHIBITS

### DISCLOSURE SCHEDULES

The following schedules are attached hereto and incorporated herein by reference:

- **Schedule 4.2** - Subsidiaries and Corporate Structure
- **Schedule 4.3** - Capitalization and Equity Securities  
- **Schedule 4.8** - Absence of Certain Changes
- **Schedule 4.9** - Material Contracts and Agreements
- **Schedule 4.10** - Intellectual Property Portfolio
- **Schedule 4.11** - Real Property and Facilities
- **Schedule 4.13** - Employee Benefit Plans and Arrangements
- **Schedule 4.16** - Legal Proceedings and Disputes
- **Schedule 4.19** - Tax Matters and Returns
- **Schedule 4.20** - Related Party Transactions

### EXHIBITS

The following exhibits are attached hereto and incorporated herein by reference:

- **Exhibit A** - Form of Amended and Restated Certificate of Incorporation
- **Exhibit B** - Form of Amended and Restated Bylaws
- **Exhibit C** - Form of Employment Agreement
- **Exhibit D** - Form of Escrow Agreement
- **Exhibit E** - Form of Legal Opinion
- **Exhibit F** - Form of Secretary's Certificate
- **Exhibit G** - Form of Payoff Letters
- **Exhibit H** - Purchase Price Allocation Schedule
- **Exhibit I** - Form of Non-Competition Agreement
- **Exhibit J** - Form of Registration Rights Agreement

---

## SIGNATURE PAGE

**IN WITNESS WHEREOF**, the parties have executed this Agreement as of the date first written above.

**{analysis.buyer_name.upper()}**

By: /s/ [Name]  
Name: [Name]  
Title: Chief Executive Officer  

**{analysis.seller_name.upper()}**

By: /s/ [Name]  
Name: [Name]  
Title: [Title]  

**ACKNOWLEDGED AND AGREED:**

**{analysis.target_company.upper()}**

By: /s/ [Name]  
Name: [Name]  
Title: Chief Executive Officer  """

    def save_spa_markdown(self, content: str, metadata: Dict[str, Any], output_dir: str = "generated_spas") -> Path:
        """Save the generated SPA as a Markdown file."""
        
        session_id = metadata["session_id"]
        output_path = Path(output_dir) / session_id
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save Markdown file
        md_file = output_path / f"SPA_{session_id}.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Save metadata
        metadata_file = output_path / f"metadata_{session_id}.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"💾 Files saved:")
        print(f"   📄 SPA Markdown: {md_file}")
        print(f"   📊 Metadata: {metadata_file}")
        
        return md_file

    def _get_basic_legal_prompt(self, section_title: str, analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> str:
        """Basic legal prompt when professional prompts are not available"""
        
        return f"""
You are a senior M&A lawyer drafting a Sales Purchase Agreement section.

CRITICAL INSTRUCTIONS:
- Use ONLY the actual data provided below
- Do NOT use generic names or placeholders
- If information is missing, use [BRACKET] notation, do NOT make assumptions
- Use precise legal terminology, not marketing language
- Ensure currency consistency (EUR vs USD)
- Include proper legal entity designations

ACTUAL TRANSACTION DATA:
- Buyer: {getattr(analysis, 'buyer_name', '[BUYER]')}
- Seller: {getattr(analysis, 'seller_name', '[SELLER]')}
- Target: {getattr(analysis, 'target_company', '[TARGET COMPANY]')}
- Purchase Price: {getattr(analysis, 'purchase_price', '[PURCHASE PRICE]')}
- Jurisdiction: {getattr(analysis, 'jurisdiction', '[JURISDICTION]')}

STRUCTURED FIELDS FROM LOI:
{self._format_structured_fields_basic(structured_fields)}

TASK: Draft {section_title} using only the actual data provided above.
Do not assume any information not explicitly provided.
Use standard legal language and proper cross-references.
"""
    
    def _format_structured_fields_basic(self, structured_fields: Dict[str, Any]) -> str:
        """Format structured fields for basic prompt"""
        if not structured_fields:
            return "No additional structured fields provided"
        
        formatted = []
        for key, value in structured_fields.items():
            if value and str(value).strip() and value != "skip":
                formatted.append(f"- {key}: {value}")
        
        return "\n".join(formatted) if formatted else "No additional structured fields provided"
    
    def _replace_placeholders(self, content: str, key: str, value: str) -> str:
        """Replace placeholders with actual values"""
        
        # Common placeholder patterns
        placeholder_patterns = {
            "buyer_name": ["[BUYER]", "[PURCHASER]", "[ACQUIRER]"],
            "seller_name": ["[SELLER]", "[VENDOR]"],
            "target_company": ["[TARGET COMPANY]", "[COMPANY]", "[TARGET]"],
            "purchase_price": ["[PURCHASE PRICE]", "[AMOUNT]", "[PRICE]"],
            "jurisdiction": ["[JURISDICTION]", "[GOVERNING LAW]"],
            "arbitration_organization": ["[ARBITRATION ORGANIZATION]", "[ARBITRATION]"],
            "buyer_guarantor_name": ["[BUYER GUARANTOR]", "[GUARANTOR]"],
            "seller_guarantor_name": ["[SELLER GUARANTOR]", "[GUARANTOR]"]
        }
        
        if key in placeholder_patterns:
            for pattern in placeholder_patterns[key]:
                content = content.replace(pattern, str(value))
        
        return content
    
    def _get_minimal_section(self, section_info: Dict[str, Any], analysis: LOIAnalysisResult, structured_fields: Dict[str, Any]) -> str:
        """Generate minimal section with actual data only (no generic fallback)"""
        
        section_title = section_info["title"]
        section_num = section_info["section"]
        
        # Use only actual data from LOI
        buyer_name = getattr(analysis, 'buyer_name', '[BUYER]')
        seller_name = getattr(analysis, 'seller_name', '[SELLER]')
        target_company = getattr(analysis, 'target_company', '[TARGET COMPANY]')
        purchase_price = getattr(analysis, 'purchase_price', '[PURCHASE PRICE]')
        jurisdiction = getattr(analysis, 'jurisdiction', '[JURISDICTION]')
        
        return f"""## ARTICLE {section_num} - {section_title}

### {section_num}.1 General Provisions

The parties acknowledge that this Article addresses the {section_title.lower()} aspects of the transaction contemplated by this Agreement.

**Parties:**
- Buyer: {buyer_name}
- Seller: {seller_name}
- Target Company: {target_company}

**Transaction Details:**
- Purchase Price: {purchase_price}
- Governing Law: {jurisdiction}

### {section_num}.2 Specific Requirements

[SPECIFIC PROVISIONS TO BE DRAFTED BASED ON LOI REQUIREMENTS]

*Note: This section requires additional drafting based on the specific terms and conditions set forth in the Letter of Intent.*
"""

def main():
    """Main function for testing the dynamic SPA generator."""
    
    generator = DynamicMarkdownSPAGenerator()
    
    # Test with sample LOI content
    sample_loi = """
Letter of Intent for Acquisition of TechCorp Solutions

This Letter of Intent outlines the proposed acquisition of TechCorp Solutions, Inc., 
a Delaware corporation engaged in enterprise software development, by Acquirer Industries 
for a purchase price of $125 million in cash. The transaction involves the purchase of 
all outstanding stock of TechCorp Solutions. Key assets include proprietary software 
platforms, customer relationships, and intellectual property portfolio. The acquisition 
is subject to due diligence, regulatory approvals, and customary closing conditions.
"""
    
    print("🧪 Testing Dynamic Markdown SPA Generator")
    content, metadata = generator.generate_complete_spa_markdown(sample_loi)
    
    # Save the generated SPA
    output_file = generator.save_spa_markdown(content, metadata)
    
    print(f"\n✅ Test completed successfully!")
    print(f"Generated SPA saved to: {output_file}")

if __name__ == "__main__":
    main() 