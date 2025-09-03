"""
SPA Assembly Agent

This agent assembles all dynamically generated clauses into a final comprehensive
Sales Purchase Agreement document using the dynamic template structure.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from base_agent import BaseAgent, AgentState
from services.contextual_memory_service import ContextualMemoryService
from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

class SPAAssemblyState(AgentState):
    """State for SPA assembly process"""
    session_id: str
    assembled_document: str = ""
    template_variables: Dict[str, str] = Field(default_factory=dict)
    assembly_errors: List[str] = Field(default_factory=list)
    document_length: int = 0
    estimated_pages: int = 0
    status: str = "pending"

class SPAAssemblyAgent(BaseAgent):
    """
    Agent responsible for assembling generated clauses into final SPA document
    """
    
    def __init__(self):
        super().__init__("SPAAssembly")
        self.memory_service = ContextualMemoryService()
        
        # Table of contents structure
        self.toc_structure = [
            {"section": "1", "title": "Definitions, Construction and Interpretation", "key": "definitions_section"},
            {"section": "2", "title": "Sale and Purchase", "key": "sale_and_purchase_section"},
            {"section": "3", "title": "Purchase Price and Adjustment Mechanism", "key": "purchase_price_section"},
            {"section": "4", "title": "Conditions Precedent", "subsections": [
                {"section": "4.1", "title": "Conditions to Obligations of Seller", "key": "seller_conditions_section"},
                {"section": "4.2", "title": "Conditions to Obligations of Buyer", "key": "buyer_conditions_section"},
                {"section": "4.3", "title": "Mutual Conditions", "key": "mutual_conditions_section"}
            ]},
            {"section": "5", "title": "Pre-Closing Covenants", "key": "pre_closing_covenants_section"},
            {"section": "6", "title": "Closing", "key": "closing_section"},
            {"section": "7", "title": "Representations and Warranties", "subsections": [
                {"section": "7.1", "title": "Representations and Warranties of Seller", "key": "seller_representations_section"},
                {"section": "7.2", "title": "Representations and Warranties of the Company", "key": "company_representations_section"},
                {"section": "7.3", "title": "Representations and Warranties of Buyer", "key": "buyer_representations_section"}
            ]},
            {"section": "8", "title": "Disclosure Against Warranties", "key": "disclosure_section"},
            {"section": "9", "title": "Indemnification", "key": "indemnification_section"},
            {"section": "10", "title": "Limitations on Liability", "key": "liability_limitations_section"},
            {"section": "11", "title": "Post-Closing Covenants", "key": "post_closing_covenants_section"},
            {"section": "12", "title": "Employee Matters", "key": "employee_matters_section"},
            {"section": "13", "title": "Tax Covenant", "key": "tax_covenant_section"},
            {"section": "14", "title": "Restrictive Covenants", "key": "restrictive_covenants_section"},
            {"section": "15", "title": "Data Privacy and Intellectual Property", "key": "data_privacy_ip_section"},
            {"section": "16", "title": "Environmental Matters", "key": "environmental_section"},
            {"section": "17", "title": "Compliance and Regulatory", "key": "compliance_regulatory_section"},
            {"section": "18", "title": "Insurance", "key": "insurance_section"},
            {"section": "19", "title": "Dispute Resolution", "key": "dispute_resolution_section"},
            {"section": "20", "title": "Confidentiality", "key": "confidentiality_section"},
            {"section": "21", "title": "Announcements", "key": "announcements_section"},
            {"section": "22", "title": "Termination", "key": "termination_section"},
            {"section": "23", "title": "Payments", "key": "payments_section"},
            {"section": "24", "title": "General Provisions", "key": "general_provisions_section"}
        ]
    
    def create_state(self, input_data: Dict[str, Any]) -> SPAAssemblyState:
        """Create initial state for SPA assembly"""
        return SPAAssemblyState(
            session_id=input_data.get("session_id", ""),
            input_data=input_data,
            output_data={}
        )
    
    async def process(self, state: SPAAssemblyState) -> SPAAssemblyState:
        """Main processing method for SPA assembly"""
        try:
            logger.info(f"Starting SPA assembly for session {state.session_id}")
            
            # Step 1: Retrieve all generated clauses
            generated_clauses = self._retrieve_generated_clauses(state)
            
            # Step 2: Build template variables
            state.template_variables = self._build_template_variables(state, generated_clauses)
            
            # Step 3: Generate table of contents
            toc = self._generate_table_of_contents(generated_clauses)
            state.template_variables["table_of_contents"] = toc
            
            # Step 4: Assemble the document
            state.assembled_document = self._assemble_document(state.template_variables)
            
            # Step 5: Calculate document metrics
            state.document_length = len(state.assembled_document)
            state.estimated_pages = max(1, state.document_length // 2500)  # ~2500 chars per page
            
            # Step 6: Save assembled document
            output_filename = self._save_assembled_document(state)
            
            state.status = "completed"
            state.output_data = {
                "assembled_document": state.assembled_document,
                "document_length": state.document_length,
                "estimated_pages": state.estimated_pages,
                "output_filename": output_filename,
                "session_id": state.session_id
            }
            
            logger.info(f"SPA assembly completed for session {state.session_id}")
            
        except Exception as e:
            logger.error(f"Error in SPA assembly: {str(e)}")
            state.assembly_errors.append(f"Assembly error: {str(e)}")
            state.status = "failed"
            
        return state
    
    def _retrieve_generated_clauses(self, state: SPAAssemblyState) -> Dict[str, Any]:
        """Retrieve all generated clauses from contextual memory"""
        try:
            generated_clauses = self.memory_service.get_all_generated_clauses(state.session_id)
            logger.info(f"Retrieved {len(generated_clauses)} generated clauses")
            return generated_clauses
            
        except Exception as e:
            logger.error(f"Error retrieving clauses: {str(e)}")
            state.assembly_errors.append(f"Clause retrieval error: {str(e)}")
            return {}
    
    def _build_template_variables(self, state: SPAAssemblyState, generated_clauses: Dict[str, Any]) -> Dict[str, str]:
        """Build template variables from generated clauses and context"""
        
        # Get LOI and document context
        loi_context = self.memory_service.get_loi_context(state.session_id)
        doc_context = self.memory_service.get_document_context(state.session_id)
        
        template_vars = {}
        
        # Map generated clauses to template variables
        for section_key, clause_context in generated_clauses.items():
            template_vars[section_key] = clause_context.clause_content
        
        # Add basic document information
        if loi_context:
            parties = loi_context.parties or {}
            financial_terms = loi_context.financial_terms or {}
            
            # Extract party information
            template_vars["signing_date"] = datetime.now().strftime("%B %d, %Y")
            
            # Add fallback content for missing sections
            self._add_fallback_sections(template_vars, loi_context, doc_context)
        
        return template_vars
    
    def _add_fallback_sections(self, template_vars: Dict[str, str], loi_context: Any, doc_context: Any):
        """Add fallback content for any missing sections"""
        
        # Define minimal fallback content for essential sections
        fallbacks = {
            "parties_section": self._generate_fallback_parties(loi_context),
            "recitals_section": self._generate_fallback_recitals(loi_context),
            "signature_blocks": self._generate_signature_blocks(loi_context),
            "document_footer": self._generate_document_footer()
        }
        
        # Add fallbacks only for missing sections
        for key, fallback_content in fallbacks.items():
            if key not in template_vars or not template_vars[key].strip():
                template_vars[key] = fallback_content
                logger.info(f"Added fallback content for {key}")
    
    def _generate_fallback_parties(self, loi_context: Any) -> str:
        """Generate fallback parties section"""
        if loi_context and loi_context.parties:
            parties = loi_context.parties
            return f"""
**PARTIES:**

1. **{parties.get('seller', 'SELLER NAME')}**, a [JURISDICTION] [ENTITY TYPE] (the "**Seller**");

2. **{parties.get('buyer', 'BUYER NAME')}**, a [JURISDICTION] [ENTITY TYPE] (the "**Buyer**"); and

3. **{parties.get('target', 'TARGET COMPANY')}**, a [JURISDICTION] [ENTITY TYPE] (the "**Company**").

Each a "**Party**" and together the "**Parties**".
            """
        else:
            return "[PARTIES SECTION - TO BE COMPLETED BASED ON TRANSACTION DETAILS]"
    
    def _generate_fallback_recitals(self, loi_context: Any) -> str:
        """Generate fallback recitals section"""
        if loi_context:
            business_desc = getattr(loi_context, 'business_description', 'business operations')
            return f"""
**WHEREAS**, the Seller owns the Company, which operates {business_desc};

**WHEREAS**, the Buyer desires to acquire the Company as part of its strategic growth initiative;

**WHEREAS**, the Parties have negotiated the terms and conditions for the acquisition of the Company;

**NOW, THEREFORE**, in consideration of the mutual covenants and agreements contained herein, the Parties agree as follows:
            """
        else:
            return "[RECITALS SECTION - TO BE COMPLETED BASED ON TRANSACTION DETAILS]"
    
    def _generate_signature_blocks(self, loi_context: Any) -> str:
        """Generate signature blocks"""
        if loi_context and loi_context.parties:
            parties = loi_context.parties
            return f"""
**SELLER:**

{parties.get('seller', '[SELLER NAME]')}

By: _________________________
Name: [NAME]
Title: [TITLE]

**BUYER:**

{parties.get('buyer', '[BUYER NAME]')}

By: _________________________
Name: [NAME]  
Title: [TITLE]
            """
        else:
            return """
**SELLER:**

[SELLER NAME]

By: _________________________
Name: [NAME]
Title: [TITLE]

**BUYER:**

[BUYER NAME]

By: _________________________
Name: [NAME]
Title: [TITLE]
            """
    
    def _generate_document_footer(self) -> str:
        """Generate document footer"""
        return f"""
*This Sales Purchase Agreement was dynamically generated based on Letter of Intent analysis on {datetime.now().strftime("%B %d, %Y")}. 
The document contains transaction-specific provisions tailored to the parties' requirements and industry considerations.*

**Document Generation Details:**
- Generation Method: Dynamic, Context-Aware Clause Generation
- Template: Adaptive SPA Framework
- Content: Transaction-Specific Provisions
- Date Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
        """
    
    def _generate_table_of_contents(self, generated_clauses: Dict[str, Any]) -> str:
        """Generate comprehensive table of contents"""
        
        toc_lines = ["# TABLE OF CONTENTS\n"]
        
        for item in self.toc_structure:
            section_num = item["section"]
            title = item["title"]
            
            # Check if this section was generated
            if "key" in item:
                if item["key"] in generated_clauses:
                    toc_lines.append(f"{section_num}. [{title}](#{section_num.lower().replace('.', '-')}-{title.lower().replace(' ', '-').replace(',', '').replace('(', '').replace(')', '')})")
                else:
                    toc_lines.append(f"{section_num}. {title} [*Not Generated*]")
            else:
                toc_lines.append(f"{section_num}. {title}")
            
            # Handle subsections
            if "subsections" in item:
                for subsection in item["subsections"]:
                    sub_num = subsection["section"]
                    sub_title = subsection["title"]
                    if subsection["key"] in generated_clauses:
                        toc_lines.append(f"   {sub_num}. [{sub_title}](#{sub_num.lower().replace('.', '-')}-{sub_title.lower().replace(' ', '-').replace(',', '').replace('(', '').replace(')', '')})")
                    else:
                        toc_lines.append(f"   {sub_num}. {sub_title} [*Not Generated*]")
        
        # Add schedules and annexes if generated
        if any(key.startswith("schedule") for key in generated_clauses.keys()):
            toc_lines.append("\n**SCHEDULES**")
            toc_lines.append("- Schedule 1: [Generated Schedules]")
        
        if any(key.startswith("annex") for key in generated_clauses.keys()):
            toc_lines.append("\n**ANNEXES**")
            toc_lines.append("- Annex A: [Generated Annexes]")
        
        return "\n".join(toc_lines)
    
    def _assemble_document(self, template_variables: Dict[str, str]) -> str:
        """Assemble the final document using the dynamic template"""
        
        try:
            # Load the dynamic template
            env = Environment(
                loader=FileSystemLoader('.'),
                trim_blocks=True,
                lstrip_blocks=True
            )
            
            template = env.get_template('dynamic_spa_template.jinja2')
            
            # Render the template with all variables
            assembled_document = template.render(**template_variables)
            
            logger.info("Successfully assembled document using dynamic template")
            return assembled_document
            
        except Exception as e:
            logger.error(f"Error assembling document: {str(e)}")
            
            # Fallback: create basic document structure
            fallback_doc = self._create_fallback_document(template_variables)
            return fallback_doc
    
    def _create_fallback_document(self, template_variables: Dict[str, str]) -> str:
        """Create fallback document if template rendering fails"""
        
        doc_parts = [
            "# DYNAMIC Sales Purchase Agreement",
            "## Generated from Letter of Intent Analysis\n",
            template_variables.get("parties_section", "[PARTIES SECTION]"),
            "\n---\n",
            template_variables.get("recitals_section", "[RECITALS SECTION]"),
            "\n---\n"
        ]
        
        # Add all generated sections
        section_order = [
            "definitions_section", "sale_and_purchase_section", "purchase_price_section",
            "seller_conditions_section", "buyer_conditions_section", "mutual_conditions_section",
            "pre_closing_covenants_section", "closing_section", "seller_representations_section",
            "company_representations_section", "buyer_representations_section", "disclosure_section",
            "indemnification_section", "liability_limitations_section", "post_closing_covenants_section",
            "employee_matters_section", "tax_covenant_section", "restrictive_covenants_section",
            "data_privacy_ip_section", "environmental_section", "compliance_regulatory_section",
            "insurance_section", "dispute_resolution_section", "confidentiality_section",
            "announcements_section", "termination_section", "payments_section", "general_provisions_section"
        ]
        
        for section_key in section_order:
            if section_key in template_variables:
                doc_parts.append(f"\n# {section_key.replace('_', ' ').upper()}\n")
                doc_parts.append(template_variables[section_key])
                doc_parts.append("\n---\n")
        
        # Add signature blocks
        doc_parts.append(template_variables.get("signature_blocks", "[SIGNATURE BLOCKS]"))
        doc_parts.append("\n---\n")
        doc_parts.append(template_variables.get("document_footer", "[DOCUMENT FOOTER]"))
        
        return "".join(doc_parts)
    
    def _save_assembled_document(self, state: SPAAssemblyState) -> str:
        """Save the assembled document to file"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"dynamic_spa_{state.session_id}_{timestamp}.md"
        
        try:
            with open(output_filename, "w", encoding='utf-8') as f:
                f.write(state.assembled_document)
            
            logger.info(f"Saved assembled document to {output_filename}")
            return output_filename
            
        except Exception as e:
            logger.error(f"Error saving document: {str(e)}")
            state.assembly_errors.append(f"Save error: {str(e)}")
            return f"error_saving_{state.session_id}.md" 