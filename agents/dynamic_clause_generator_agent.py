"""
Dynamic Clause Generator Agent

This agent generates SPA clauses iteratively, section by section, based on 
LOI content and contextual memory to ensure dynamic, context-aware documents.
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from base_agent import BaseAgent, AgentState
from services.contextual_memory_service import ContextualMemoryService
from services.llm_service import LLMService
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

class ClauseGenerationState(AgentState):
    """State for clause generation process"""
    session_id: str
    loi_analysis: Dict[str, Any] = Field(default_factory=dict)
    target_sections: List[str] = Field(default_factory=list)
    generated_sections: Dict[str, str] = Field(default_factory=dict)
    current_section: str = ""
    generation_context: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    status: str = "pending"

class DynamicClauseGeneratorAgent(BaseAgent):
    """
    Agent responsible for generating SPA clauses dynamically based on LOI content
    """
    
    def __init__(self):
        super().__init__("DynamicClauseGenerator")
        self.memory_service = ContextualMemoryService()
        self.llm_service = LLMService()
        
        # Define the standard SPA sections in logical generation order
        self.spa_sections = [
            "definitions_section",
            "parties_section", 
            "recitals_section",
            "sale_and_purchase_section",
            "purchase_price_section",
            "seller_conditions_section",
            "buyer_conditions_section", 
            "mutual_conditions_section",
            "pre_closing_covenants_section",
            "closing_section",
            "seller_representations_section",
            "company_representations_section",
            "buyer_representations_section",
            "disclosure_section",
            "indemnification_section",
            "liability_limitations_section",
            "post_closing_covenants_section",
            "employee_matters_section",
            "tax_covenant_section",
            "restrictive_covenants_section",
            "data_privacy_ip_section",
            "environmental_section",
            "compliance_regulatory_section",
            "insurance_section",
            "dispute_resolution_section",
            "confidentiality_section",
            "announcements_section",
            "termination_section",
            "payments_section",
            "general_provisions_section",
            "schedules_section",
            "annexes_section",
            "signature_blocks",
            "document_footer"
        ]
    
    def create_state(self, input_data: Dict[str, Any]) -> ClauseGenerationState:
        """Create initial state for clause generation"""
        return ClauseGenerationState(
            session_id=input_data.get("session_id", ""),
            loi_analysis=input_data.get("loi_analysis", {}),
            target_sections=input_data.get("target_sections", self.spa_sections),
            input_data=input_data,
            output_data={}
        )
    
    async def process(self, state: ClauseGenerationState) -> ClauseGenerationState:
        """Main processing method for dynamic clause generation"""
        try:
            logger.info(f"Starting dynamic clause generation for session {state.session_id}")
            
            # Step 1: Initialize contextual memory with LOI analysis
            await self._initialize_context(state)
            
            # Step 2: Generate clauses iteratively
            await self._generate_clauses_iteratively(state)
            
            # Step 3: Validate and cross-reference generated content
            await self._validate_and_cross_reference(state)
            
            state.status = "completed"
            state.output_data["generated_sections"] = state.generated_sections
            state.output_data["session_id"] = state.session_id
            
            logger.info(f"Completed clause generation for session {state.session_id}")
            
        except Exception as e:
            logger.error(f"Error in clause generation: {str(e)}")
            state.errors.append(f"Generation error: {str(e)}")
            state.status = "failed"
            
        return state
    
    async def _initialize_context(self, state: ClauseGenerationState):
        """Initialize contextual memory with LOI analysis"""
        try:
            # Create session in contextual memory
            session_id = self.memory_service.create_session(
                loi_text=state.loi_analysis.get("loi_text", ""),
                session_id=state.session_id
            )
            
            # Analyze LOI and extract context
            loi_context = await self._analyze_loi_deeply(state.loi_analysis)
            
            # Store LOI context in memory
            self.memory_service.analyze_and_store_loi_context(session_id, loi_context)
            
            # Initialize document context
            document_context = {
                "document_type": "SPA",
                "total_sections": len(state.target_sections),
                "completed_sections": [],
                "pending_sections": state.target_sections.copy(),
                "global_variables": loi_context.get("global_variables", {}),
                "document_style": "comprehensive_dynamic",
                "complexity_level": self._determine_complexity_level(loi_context),
                "target_length": "100+ pages",
                "generation_strategy": "iterative_contextual"
            }
            
            self.memory_service.store_document_context(session_id, document_context)
            
            logger.info(f"Initialized context for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error initializing context: {str(e)}")
            state.errors.append(f"Context initialization error: {str(e)}")
    
    async def _analyze_loi_deeply(self, loi_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Perform deep analysis of LOI to extract contextual information"""
        
        loi_text = loi_analysis.get("loi_text", "")
        
        # Use LLM to extract detailed context from LOI
        analysis_prompt = f"""
        Analyze the following Letter of Intent and extract detailed contextual information for generating a Sales Purchase Agreement:

        LOI Text:
        {loi_text}

        Please provide a comprehensive analysis including:

        1. **Parties Information:**
           - Buyer name, type, jurisdiction
           - Seller name, type, jurisdiction  
           - Target company details

        2. **Transaction Details:**
           - Transaction type and structure
           - Purchase price and payment terms
           - Closing timeline and conditions

        3. **Business Context:**
           - Industry and business description
           - Key assets and operations
           - Geographic scope

        4. **Financial Terms:**
           - Valuation methodology
           - Working capital and debt adjustments
           - Earn-out or contingent payments

        5. **Key Provisions:**
           - Important deal terms and conditions
           - Regulatory approvals required
           - Due diligence scope

        6. **Risk Factors:**
           - Identified risks and concerns
           - Mitigation strategies needed
           - Liability allocation considerations

        7. **Special Considerations:**
           - Unique aspects of this transaction
           - Industry-specific requirements
           - Stakeholder considerations

        8. **Global Variables:**
           - Key defined terms and values
           - Important dates and deadlines
           - Reference information

        Provide detailed, specific information that will be used to generate customized SPA clauses.
        Format as JSON with clear categories and specific details.
        """
        
        try:
            response = await self.llm_service.generate_legal_content(
                "loi_analysis", 
                "comprehensive_extraction",
                {"prompt": analysis_prompt}
            )
            
            # Parse and structure the response
            analysis_result = response.get("content", {})
            
            # Ensure we have all required sections
            default_structure = {
                "parties": {},
                "transaction_type": "stock_purchase",
                "industry": "technology",
                "business_description": "",
                "financial_terms": {},
                "key_provisions": [],
                "risk_factors": [],
                "special_considerations": [],
                "global_variables": {},
                "loi_text": loi_text
            }
            
            # Merge with defaults
            for key, default_value in default_structure.items():
                if key not in analysis_result:
                    analysis_result[key] = default_value
            
            logger.info("Completed deep LOI analysis")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in LOI analysis: {str(e)}")
            # Return basic structure if analysis fails
            return {
                "parties": {"buyer": "Buyer", "seller": "Seller", "target": "Company"},
                "transaction_type": "stock_purchase",
                "industry": "technology", 
                "business_description": "technology services business",
                "financial_terms": {"purchase_price": "TBD"},
                "key_provisions": [],
                "risk_factors": [],
                "special_considerations": [],
                "global_variables": {},
                "loi_text": loi_text
            }
    
    async def _generate_clauses_iteratively(self, state: ClauseGenerationState):
        """Generate clauses section by section with contextual awareness"""
        
        for section_name in state.target_sections:
            try:
                logger.info(f"Generating section: {section_name}")
                state.current_section = section_name
                
                # Get comprehensive context for this section
                generation_context = self.memory_service.get_generation_context(
                    state.session_id, 
                    section_name
                )
                
                # Generate the clause for this section
                clause_content = await self._generate_section_clause(
                    section_name, 
                    generation_context
                )
                
                # Store the generated clause
                clause_context = self.memory_service.store_generated_clause(
                    state.session_id,
                    section_name,
                    clause_content,
                    {
                        "dependencies": generation_context.get("dependencies", []),
                        "cross_references": generation_context.get("cross_references", []),
                        "llm_model": "gpt-4",
                        "tokens_used": len(clause_content.split()) * 1.3  # Rough estimate
                    }
                )
                
                # Update state and progress
                state.generated_sections[section_name] = clause_content
                self.memory_service.update_generation_progress(state.session_id, section_name)
                
                logger.info(f"Successfully generated section: {section_name}")
                
            except Exception as e:
                logger.error(f"Error generating section {section_name}: {str(e)}")
                state.errors.append(f"Section {section_name} error: {str(e)}")
                # Generate a placeholder to maintain document structure
                state.generated_sections[section_name] = f"[{section_name.upper()} - Error in generation]"
    
    async def _generate_section_clause(self, section_name: str, context: Dict[str, Any]) -> str:
        """Generate a specific section clause using LLM with full context"""
        
        # Build comprehensive prompt with context
        prompt = self._build_section_prompt(section_name, context)
        
        try:
            response = await self.llm_service.generate_legal_content(
                "clause_generation",
                section_name,
                {"prompt": prompt, "context": context}
            )
            
            return response.get("content", f"[Generated content for {section_name}]")
            
        except Exception as e:
            logger.error(f"Error generating clause for {section_name}: {str(e)}")
            return f"[Error generating {section_name}: {str(e)}]"
    
    def _build_section_prompt(self, section_name: str, context: Dict[str, Any]) -> str:
        """Build detailed prompt for section generation"""
        
        loi_context = context.get("loi_context", {})
        document_context = context.get("document_context", {})
        previously_generated = context.get("previously_generated_sections", [])
        cross_references = context.get("cross_references", [])
        section_requirements = context.get("section_requirements", {})
        
        # Section-specific prompt templates
        section_prompts = {
            "definitions_section": self._get_definitions_prompt,
            "parties_section": self._get_parties_prompt,
            "recitals_section": self._get_recitals_prompt,
            "purchase_price_section": self._get_purchase_price_prompt,
            "indemnification_section": self._get_indemnification_prompt,
            "representations_section": self._get_representations_prompt
        }
        
        # Get section-specific prompt or use generic
        prompt_builder = section_prompts.get(section_name, self._get_generic_prompt)
        
        return prompt_builder(section_name, context)
    
    def _get_definitions_prompt(self, section_name: str, context: Dict[str, Any]) -> str:
        """Generate prompt for definitions section"""
        loi_context = context.get("loi_context", {})
        
        return f"""
        Generate a comprehensive Definitions section for a Sales Purchase Agreement based on the following LOI context:

        **LOI Context:**
        - Transaction Type: {loi_context.get('transaction_type', 'stock_purchase')}
        - Industry: {loi_context.get('industry', 'technology')}
        - Business: {loi_context.get('business_description', '')}
        - Parties: {json.dumps(loi_context.get('parties', {}), indent=2)}
        - Financial Terms: {json.dumps(loi_context.get('financial_terms', {}), indent=2)}

        **Requirements:**
        1. Create detailed definitions for all key terms used in this specific transaction
        2. Include industry-specific terminology relevant to {loi_context.get('industry', 'this business')}
        3. Ensure definitions support the transaction structure described in the LOI
        4. Include financial terms and calculation methodologies
        5. Use precise legal language with proper cross-references

        **Essential Definitions to Include:**
        - All party names and entities
        - Transaction-specific terms
        - Financial calculation terms
        - Industry-specific terms
        - Legal and procedural terms

        Generate comprehensive definitions that are specifically tailored to this transaction, not generic boilerplate.
        """
    
    def _get_parties_prompt(self, section_name: str, context: Dict[str, Any]) -> str:
        """Generate prompt for parties section"""
        loi_context = context.get("loi_context", {})
        parties = loi_context.get("parties", {})
        
        return f"""
        Generate a detailed Parties section for this Sales Purchase Agreement:

        **Party Information from LOI:**
        {json.dumps(parties, indent=2)}

        **Requirements:**
        1. Properly identify all parties with full legal names and jurisdictions
        2. Include complete addresses and organizational details
        3. Define roles clearly (Seller, Buyer, Target Company, Guarantors if any)
        4. Include proper entity type descriptions
        5. Use formal legal structure and language

        Generate party descriptions that are specific to this transaction, including:
        - Exact legal entity names and formations
        - Proper jurisdictional information
        - Complete address details
        - Any parent/subsidiary relationships mentioned in the LOI
        - Guarantor information if applicable

        Ensure the party section supports the specific transaction structure described in the LOI.
        """
    
    def _get_purchase_price_prompt(self, section_name: str, context: Dict[str, Any]) -> str:
        """Generate prompt for purchase price section"""
        loi_context = context.get("loi_context", {})
        financial_terms = loi_context.get("financial_terms", {})
        
        return f"""
        Generate a comprehensive Purchase Price section based on this LOI:

        **Financial Terms from LOI:**
        {json.dumps(financial_terms, indent=2)}

        **LOI Context:**
        - Business Type: {loi_context.get('business_description', '')}
        - Industry: {loi_context.get('industry', '')}

        **Requirements:**
        1. Create detailed purchase price calculation methodology
        2. Include working capital and debt adjustments appropriate for this business
        3. Define earn-out provisions if mentioned in LOI
        4. Include escrow and security arrangements
        5. Specify payment terms and timing
        6. Include post-closing adjustment procedures

        **Generate sections covering:**
        - Base purchase price determination
        - Working capital adjustment mechanism (specific to this business type)
        - Net debt calculation and adjustments
        - Earn-out provisions (if applicable based on LOI)
        - Payment procedures and timing
        - Dispute resolution for price adjustments
        - Escrow arrangements

        Ensure all provisions are tailored to the specific business and transaction described in the LOI.
        """
    
    def _get_generic_prompt(self, section_name: str, context: Dict[str, Any]) -> str:
        """Generate generic prompt for any section"""
        loi_context = context.get("loi_context", {})
        section_requirements = context.get("section_requirements", {})
        cross_references = context.get("cross_references", [])
        
        return f"""
        Generate a comprehensive {section_name.replace('_', ' ').title()} section for a Sales Purchase Agreement.

        **LOI Context:**
        - Industry: {loi_context.get('industry', 'technology')}
        - Business: {loi_context.get('business_description', '')}
        - Transaction Type: {loi_context.get('transaction_type', 'stock_purchase')}
        - Key Provisions: {loi_context.get('key_provisions', [])}
        - Risk Factors: {loi_context.get('risk_factors', [])}
        - Special Considerations: {loi_context.get('special_considerations', [])}

        **Cross-References to Consider:**
        {cross_references}

        **Section Requirements:**
        {json.dumps(section_requirements, indent=2)}

        **Instructions:**
        1. Generate detailed, comprehensive provisions specific to this transaction
        2. Consider the industry and business type when crafting clauses
        3. Address the specific risks and considerations mentioned in the LOI
        4. Ensure consistency with cross-referenced sections
        5. Use precise legal language appropriate for M&A transactions
        6. Include all necessary subsections and detailed provisions
        7. Make provisions substantive and transaction-specific, not generic boilerplate

        Generate content that is specifically tailored to this transaction context and industry.
        """
    
    async def _validate_and_cross_reference(self, state: ClauseGenerationState):
        """Validate generated content and ensure cross-references are accurate"""
        try:
            # Get all generated clauses
            all_clauses = self.memory_service.get_all_generated_clauses(state.session_id)
            
            # Validate each clause for consistency and completeness
            validation_results = await self._validate_clauses(all_clauses)
            
            # Update state with validation results
            if validation_results.get("errors"):
                state.errors.extend(validation_results["errors"])
            
            logger.info(f"Validation completed for session {state.session_id}")
            
        except Exception as e:
            logger.error(f"Error in validation: {str(e)}")
            state.errors.append(f"Validation error: {str(e)}")
    
    async def _validate_clauses(self, all_clauses: Dict[str, Any]) -> Dict[str, Any]:
        """Validate generated clauses for consistency and completeness"""
        
        validation_prompt = f"""
        Review the following generated SPA clauses for consistency, completeness, and cross-reference accuracy:

        **Generated Sections:**
        {json.dumps({name: clause.clause_content[:500] + "..." for name, clause in all_clauses.items()}, indent=2)}

        **Validation Requirements:**
        1. Check for consistent defined terms usage
        2. Verify cross-references are accurate
        3. Ensure financial terms are consistent across sections
        4. Validate party names and references are consistent
        5. Check for completeness of required provisions

        Provide validation results with any identified issues or inconsistencies.
        """
        
        try:
            response = await self.llm_service.generate_legal_content(
                "validation",
                "cross_reference_check", 
                {"prompt": validation_prompt}
            )
            
            return response.get("content", {"status": "validated"})
            
        except Exception as e:
            logger.error(f"Error in clause validation: {str(e)}")
            return {"errors": [f"Validation error: {str(e)}"]}
    
    def _determine_complexity_level(self, loi_context: Dict[str, Any]) -> str:
        """Determine complexity level based on LOI content"""
        
        complexity_factors = [
            len(loi_context.get("key_provisions", [])),
            len(loi_context.get("risk_factors", [])),
            len(loi_context.get("special_considerations", [])),
            "international" in str(loi_context).lower(),
            "regulatory" in str(loi_context).lower(),
            "earn" in str(loi_context).lower()  # earn-out provisions
        ]
        
        complexity_score = sum(1 for factor in complexity_factors if factor)
        
        if complexity_score >= 6:
            return "high"
        elif complexity_score >= 3:
            return "standard"
        else:
            return "basic" 