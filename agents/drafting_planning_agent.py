"""
Drafting Planning Agent
Creates drafting strategy and plans document structure using selected template
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from agents.base_agent import BaseAgent, AgentType, AgentState
from agents.template_store import DocumentType
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)


class DraftingPlanningAgent(BaseAgent):
    """Agent for creating comprehensive drafting strategy and document planning"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        super().__init__(AgentType.PLANNING, "DraftingPlanningAgent")
        self.llm_service = llm_service or LLMService()
        
        # Document structure templates
        self.document_structures = {
            DocumentType.SPA: self._get_spa_structure(),
            DocumentType.SAFE: self._get_safe_structure(),
            DocumentType.TERM_SHEET: self._get_term_sheet_structure(),
            DocumentType.NDA: self._get_nda_structure(),
            DocumentType.EMPLOYMENT: self._get_employment_structure()
        }
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for drafting planning"""
        try:
            state.add_reasoning("Starting drafting planning process")
            
            input_data = state.input_data
            
            # Extract planning inputs
            template_selection = input_data.get("template_selection", {})
            structured_data = input_data.get("structured_data", {})
            document_context = input_data.get("document_context", {})
            
            # Create comprehensive drafting plan
            planning_result = await self._create_drafting_plan(
                template_selection, structured_data, document_context, state
            )
            
            state.output_data = planning_result
            state.add_reasoning("Completed drafting planning process")
            
            return state
            
        except Exception as e:
            state.add_error(f"Drafting planning failed: {str(e)}")
            return state
    
    async def _create_drafting_plan(self, template_selection: Dict[str, Any], 
                                  structured_data: Dict[str, Any], 
                                  document_context: Dict[str, Any], 
                                  state: AgentState) -> Dict[str, Any]:
        """Create comprehensive drafting plan"""
        
        # Extract document type
        document_type_str = structured_data.get("document_type") or template_selection.get("selected_template", {}).get("document_type")
        if not document_type_str:
            raise ValueError("Document type is required for planning")
        
        document_type = DocumentType(document_type_str)
        
        state.add_reasoning(f"Planning for {document_type.value} document")
        
        # Get base document structure
        base_structure = self.document_structures.get(document_type, self._get_default_structure())
        
        # Customize structure based on context
        customized_structure = await self._customize_structure(
            base_structure, structured_data, template_selection, state
        )
        
        # Create clause generation plan
        clause_plan = await self._create_clause_plan(
            customized_structure, structured_data, document_type, state
        )
        
        # Identify dependencies and sequencing
        dependencies = self._analyze_dependencies(clause_plan)
        generation_sequence = self._plan_generation_sequence(clause_plan, dependencies)
        
        # Risk assessment and mitigation planning
        risk_assessment = await self._assess_planning_risks(
            customized_structure, structured_data, template_selection, state
        )
        
        # Quality control planning
        quality_plan = self._create_quality_plan(document_type, structured_data)
        
        # Variable mapping and substitution plan
        variable_plan = self._create_variable_plan(
            template_selection, structured_data, customized_structure
        )
        
        state.add_decision(
            f"Created drafting plan for {document_type.value}",
            f"Sections: {len(customized_structure)}, Clauses: {len(clause_plan)}",
            0.8
        )
        
        return {
            "document_type": document_type.value,
            "document_structure": customized_structure,
            "clause_plan": clause_plan,
            "generation_sequence": generation_sequence,
            "dependencies": dependencies,
            "variable_plan": variable_plan,
            "risk_assessment": risk_assessment,
            "quality_plan": quality_plan,
            "template_info": template_selection,
            "planning_metadata": {
                "total_sections": len(customized_structure),
                "total_clauses": len(clause_plan),
                "estimated_complexity": self._estimate_complexity(clause_plan),
                "estimated_generation_time": self._estimate_generation_time(clause_plan)
            }
        }
    
    async def _customize_structure(self, base_structure: List[Dict[str, Any]], 
                                 structured_data: Dict[str, Any], 
                                 template_selection: Dict[str, Any], 
                                 state: AgentState) -> List[Dict[str, Any]]:
        """Customize document structure based on specific requirements"""
        customized = base_structure.copy()
        
        # Add context-specific sections
        negotiation_stance = structured_data.get("negotiation_stance", "balanced")
        
        # For SPA documents
        if structured_data.get("document_type") == "share_purchase_agreement":
            # Add escrow section if payment structure includes escrow
            payment_structure = structured_data.get("payment_structure", "")
            if "escrow" in payment_structure.lower():
                escrow_section = {
                    "section_id": "escrow_provisions",
                    "title": "Escrow Provisions",
                    "priority": 6,
                    "required": True,
                    "clauses": ["escrow_agreement", "escrow_release"],
                    "customization_reason": "Payment structure includes escrow"
                }
                customized.append(escrow_section)
            
            # Add employee matters if it's an asset purchase
            if "employee" in structured_data.get("transaction_context", "").lower():
                employee_section = {
                    "section_id": "employee_matters",
                    "title": "Employee Matters",
                    "priority": 7,
                    "required": False,
                    "clauses": ["employee_retention", "benefit_continuation"],
                    "customization_reason": "Transaction involves employee considerations"
                }
                customized.append(employee_section)
        
        # For SAFE documents
        elif structured_data.get("document_type") == "safe":
            # Add pro rata section if requested
            if structured_data.get("pro_rata_rights"):
                pro_rata_section = {
                    "section_id": "pro_rata_rights",
                    "title": "Pro Rata Rights",
                    "priority": 5,
                    "required": False,
                    "clauses": ["pro_rata_provision"],
                    "customization_reason": "Pro rata rights requested"
                }
                customized.append(pro_rata_section)
        
        # Sort by priority
        customized.sort(key=lambda x: x.get("priority", 999))
        
        state.add_reasoning(f"Customized structure with {len(customized)} sections")
        
        return customized
    
    async def _create_clause_plan(self, structure: List[Dict[str, Any]], 
                                structured_data: Dict[str, Any], 
                                document_type: DocumentType, 
                                state: AgentState) -> List[Dict[str, Any]]:
        """Create detailed plan for clause generation"""
        clause_plan = []
        
        for section in structure:
            section_clauses = section.get("clauses", [])
            
            for clause_type in section_clauses:
                clause_info = {
                    "clause_type": clause_type,
                    "section_id": section["section_id"],
                    "section_title": section["title"],
                    "priority": section.get("priority", 999),
                    "required": section.get("required", True),
                    "generation_strategy": self._determine_generation_strategy(
                        clause_type, structured_data
                    ),
                    "customization_level": self._assess_customization_needs(
                        clause_type, structured_data
                    ),
                    "risk_level": self._assess_clause_risk_level(clause_type),
                    "variables": self._identify_clause_variables(clause_type, structured_data),
                    "dependencies": self._identify_clause_dependencies(clause_type),
                    "alternatives": self._identify_clause_alternatives(clause_type)
                }
                
                clause_plan.append(clause_info)
        
        state.add_reasoning(f"Created plan for {len(clause_plan)} clauses")
        
        return clause_plan
    
    def _determine_generation_strategy(self, clause_type: str, structured_data: Dict[str, Any]) -> str:
        """Determine best generation strategy for a clause"""
        negotiation_stance = structured_data.get("negotiation_stance", "balanced")
        
        # High-risk clauses should use template-based or hybrid approach
        high_risk_clauses = ["indemnification", "representations", "warranties"]
        if clause_type in high_risk_clauses:
            return "hybrid"
        
        # Standard clauses can use template-based
        standard_clauses = ["governing_law", "dispute_resolution", "definitions"]
        if clause_type in standard_clauses:
            return "template_based"
        
        # Custom or complex clauses use AI-assisted
        return "hybrid"
    
    def _assess_customization_needs(self, clause_type: str, structured_data: Dict[str, Any]) -> str:
        """Assess how much customization a clause will need"""
        # Standard clauses need minimal customization
        if clause_type in ["governing_law", "dispute_resolution"]:
            return "low"
        
        # Financial clauses need moderate customization
        if clause_type in ["purchase_price", "payment_terms", "valuation_cap"]:
            return "medium"
        
        # Complex legal clauses need high customization
        if clause_type in ["indemnification", "representations", "warranties"]:
            return "high"
        
        return "medium"
    
    def _assess_clause_risk_level(self, clause_type: str) -> str:
        """Assess inherent risk level of a clause type"""
        high_risk = ["indemnification", "representations", "warranties", "personal_guarantee"]
        medium_risk = ["purchase_price", "closing_conditions", "covenants"]
        
        if clause_type in high_risk:
            return "high"
        elif clause_type in medium_risk:
            return "medium"
        else:
            return "low"
    
    def _identify_clause_variables(self, clause_type: str, structured_data: Dict[str, Any]) -> List[str]:
        """Identify variables needed for a clause"""
        variable_mapping = {
            "purchase_sale": ["SHARES_QUANTITY", "SHARE_CLASS", "COMPANY_NAME"],
            "purchase_price": ["PURCHASE_PRICE", "PAYMENT_TERMS"],
            "valuation_cap": ["VALUATION_CAP"],
            "investment_amount": ["INVESTMENT_AMOUNT"],
            "governing_law": ["JURISDICTION"],
            "parties": ["PURCHASER_NAME", "SELLER_NAME", "COMPANY_NAME"],
            "closing_date": ["CLOSING_DATE"],
            "indemnification": ["INDEMNITY_THRESHOLD", "INDEMNITY_CAP", "SURVIVAL_PERIOD"]
        }
        
        return variable_mapping.get(clause_type, [])
    
    def _identify_clause_dependencies(self, clause_type: str) -> List[str]:
        """Identify which clauses this clause depends on"""
        dependency_mapping = {
            "purchase_price": ["purchase_sale"],
            "closing_conditions": ["purchase_sale", "purchase_price"],
            "indemnification": ["representations", "warranties"],
            "dispute_resolution": ["governing_law"],
            "escrow_release": ["escrow_agreement"]
        }
        
        return dependency_mapping.get(clause_type, [])
    
    def _identify_clause_alternatives(self, clause_type: str) -> List[str]:
        """Identify alternative clauses or variations"""
        alternatives_mapping = {
            "indemnification": ["buyer_favorable_indemnification", "seller_favorable_indemnification"],
            "liquidation_preference": ["participating_preferred", "non_participating_preferred"],
            "anti_dilution": ["weighted_average_broad", "weighted_average_narrow"]
        }
        
        return alternatives_mapping.get(clause_type, [])
    
    def _analyze_dependencies(self, clause_plan: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Analyze dependencies between clauses"""
        dependencies = {}
        
        for clause_info in clause_plan:
            clause_type = clause_info["clause_type"]
            deps = clause_info.get("dependencies", [])
            
            if deps:
                dependencies[clause_type] = deps
        
        return dependencies
    
    def _plan_generation_sequence(self, clause_plan: List[Dict[str, Any]], 
                                dependencies: Dict[str, List[str]]) -> List[str]:
        """Plan the sequence for clause generation considering dependencies"""
        # Sort by priority first
        sorted_clauses = sorted(clause_plan, key=lambda x: x.get("priority", 999))
        
        sequence = []
        generated = set()
        
        def can_generate(clause_type: str) -> bool:
            deps = dependencies.get(clause_type, [])
            return all(dep in generated for dep in deps)
        
        # Generate clauses in dependency order
        remaining = [c["clause_type"] for c in sorted_clauses]
        
        while remaining:
            progress_made = False
            
            for clause_type in remaining[:]:
                if can_generate(clause_type):
                    sequence.append(clause_type)
                    generated.add(clause_type)
                    remaining.remove(clause_type)
                    progress_made = True
            
            # If no progress made, break the cycle by adding the next clause
            if not progress_made and remaining:
                sequence.append(remaining[0])
                generated.add(remaining[0])
                remaining.remove(remaining[0])
        
        return sequence
    
    async def _assess_planning_risks(self, structure: List[Dict[str, Any]], 
                                   structured_data: Dict[str, Any], 
                                   template_selection: Dict[str, Any], 
                                   state: AgentState) -> Dict[str, Any]:
        """Assess risks in the drafting plan"""
        risks = {
            "high_risk_factors": [],
            "medium_risk_factors": [],
            "mitigation_strategies": [],
            "overall_risk_level": "medium"
        }
        
        # Check for high-risk clauses
        high_risk_clauses = ["indemnification", "representations", "warranties", "personal_guarantee"]
        for section in structure:
            for clause_type in section.get("clauses", []):
                if clause_type in high_risk_clauses:
                    risks["high_risk_factors"].append(f"High-risk clause: {clause_type}")
        
        # Check jurisdiction complexity
        jurisdiction = structured_data.get("jurisdiction", "")
        if jurisdiction.lower() in ["california", "new york"]:
            risks["medium_risk_factors"].append(f"Complex jurisdiction: {jurisdiction}")
        
        # Check deal size
        deal_size = self._extract_deal_size(structured_data)
        if deal_size > 10_000_000:  # Over $10M
            risks["high_risk_factors"].append("Large transaction value requires enhanced due diligence")
        
        # Add mitigation strategies
        if risks["high_risk_factors"]:
            risks["mitigation_strategies"].extend([
                "Use well-tested template clauses for high-risk provisions",
                "Include appropriate liability caps and thresholds",
                "Add comprehensive review checkpoints"
            ])
        
        # Determine overall risk level
        if len(risks["high_risk_factors"]) > 2:
            risks["overall_risk_level"] = "high"
        elif len(risks["high_risk_factors"]) > 0 or len(risks["medium_risk_factors"]) > 3:
            risks["overall_risk_level"] = "medium"
        else:
            risks["overall_risk_level"] = "low"
        
        return risks
    
    def _create_quality_plan(self, document_type: DocumentType, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create quality control plan"""
        return {
            "quality_checkpoints": [
                "clause_generation_review",
                "variable_substitution_verification",
                "cross_reference_validation",
                "compliance_check",
                "final_document_review"
            ],
            "validation_criteria": {
                "completeness": "All required clauses present",
                "consistency": "Consistent terminology and cross-references",
                "compliance": "Meets jurisdictional requirements",
                "clarity": "Clear and unambiguous language"
            },
            "review_thresholds": {
                "clause_confidence_minimum": 0.7,
                "overall_quality_minimum": 0.8,
                "compliance_score_minimum": 0.9
            }
        }
    
    def _create_variable_plan(self, template_selection: Dict[str, Any], 
                            structured_data: Dict[str, Any], 
                            structure: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create plan for variable substitution"""
        # Get template variables
        template_variables = template_selection.get("selected_template", {}).get("variables", [])
        
        # Map structured data to variables
        variable_mapping = {}
        
        # Standard mappings
        mapping_rules = {
            "COMPANY_NAME": ["company_name"],
            "PURCHASER_NAME": ["purchaser_name", "buyer_name"],
            "SELLER_NAME": ["seller_name"],
            "PURCHASE_PRICE": ["purchase_price"],
            "SHARES_QUANTITY": ["shares_quantity", "number_of_shares"],
            "JURISDICTION": ["jurisdiction"],
            "CLOSING_DATE": ["closing_date"],
            "INVESTMENT_AMOUNT": ["investment_amount"],
            "VALUATION_CAP": ["valuation_cap"],
            "PARTY_A": ["party_a", "first_party"],
            "PARTY_B": ["party_b", "second_party"]
        }
        
        for variable, possible_keys in mapping_rules.items():
            for key in possible_keys:
                if key in structured_data and structured_data[key]:
                    variable_mapping[variable] = structured_data[key]
                    break
        
        # Identify missing variables
        missing_variables = []
        for var in template_variables:
            if var not in variable_mapping:
                missing_variables.append(var)
        
        return {
            "template_variables": template_variables,
            "variable_mapping": variable_mapping,
            "missing_variables": missing_variables,
            "substitution_strategy": "progressive_substitution",
            "fallback_handling": "preserve_placeholder"
        }
    
    def _extract_deal_size(self, structured_data: Dict[str, Any]) -> float:
        """Extract deal size from structured data"""
        size_fields = ["purchase_price", "investment_amount", "transaction_value"]
        
        for field in size_fields:
            if field in structured_data:
                value = structured_data[field]
                try:
                    import re
                    if isinstance(value, str):
                        numeric = re.sub(r'[^\d.]', '', value)
                        return float(numeric) if numeric else 0.0
                    elif isinstance(value, (int, float)):
                        return float(value)
                except ValueError:
                    continue
        
        return 0.0
    
    def _estimate_complexity(self, clause_plan: List[Dict[str, Any]]) -> str:
        """Estimate overall document complexity"""
        high_complexity_count = sum(1 for c in clause_plan if c.get("customization_level") == "high")
        total_clauses = len(clause_plan)
        
        if high_complexity_count / total_clauses > 0.4:
            return "high"
        elif high_complexity_count / total_clauses > 0.2:
            return "medium"
        else:
            return "low"
    
    def _estimate_generation_time(self, clause_plan: List[Dict[str, Any]]) -> int:
        """Estimate generation time in seconds"""
        # Base time per clause
        base_time = 10
        
        # Additional time based on complexity
        complexity_multipliers = {"low": 1.0, "medium": 1.5, "high": 2.0}
        
        total_time = 0
        for clause_info in clause_plan:
            complexity = clause_info.get("customization_level", "medium")
            multiplier = complexity_multipliers.get(complexity, 1.5)
            total_time += base_time * multiplier
        
        return int(total_time)
    
    # Document structure templates
    def _get_spa_structure(self) -> List[Dict[str, Any]]:
        """Get standard SPA document structure"""
        return [
            {
                "section_id": "preamble",
                "title": "Preamble and Parties",
                "priority": 1,
                "required": True,
                "clauses": ["parties", "recitals"]
            },
            {
                "section_id": "purchase_and_sale",
                "title": "Purchase and Sale",
                "priority": 2,
                "required": True,
                "clauses": ["purchase_sale", "purchase_price"]
            },
            {
                "section_id": "representations_warranties",
                "title": "Representations and Warranties",
                "priority": 3,
                "required": True,
                "clauses": ["seller_representations", "buyer_representations"]
            },
            {
                "section_id": "covenants",
                "title": "Covenants",
                "priority": 4,
                "required": True,
                "clauses": ["pre_closing_covenants", "post_closing_covenants"]
            },
            {
                "section_id": "conditions",
                "title": "Conditions to Closing",
                "priority": 5,
                "required": True,
                "clauses": ["closing_conditions", "closing_deliverables"]
            },
            {
                "section_id": "indemnification",
                "title": "Indemnification",
                "priority": 6,
                "required": True,
                "clauses": ["indemnification", "survival_periods"]
            },
            {
                "section_id": "miscellaneous",
                "title": "Miscellaneous",
                "priority": 7,
                "required": True,
                "clauses": ["governing_law", "dispute_resolution", "entire_agreement"]
            }
        ]
    
    def _get_safe_structure(self) -> List[Dict[str, Any]]:
        """Get standard SAFE document structure"""
        return [
            {
                "section_id": "investment",
                "title": "Investment Terms",
                "priority": 1,
                "required": True,
                "clauses": ["investment_amount", "valuation_cap", "discount_rate"]
            },
            {
                "section_id": "conversion",
                "title": "Conversion Provisions",
                "priority": 2,
                "required": True,
                "clauses": ["conversion_provisions", "liquidation_event"]
            },
            {
                "section_id": "representations",
                "title": "Representations",
                "priority": 3,
                "required": True,
                "clauses": ["company_representations", "investor_representations"]
            },
            {
                "section_id": "miscellaneous",
                "title": "Miscellaneous",
                "priority": 4,
                "required": True,
                "clauses": ["governing_law", "amendment", "entire_agreement"]
            }
        ]
    
    def _get_term_sheet_structure(self) -> List[Dict[str, Any]]:
        """Get standard Term Sheet structure"""
        return [
            {
                "section_id": "investment_terms",
                "title": "Investment Terms",
                "priority": 1,
                "required": True,
                "clauses": ["investment_amount", "valuation", "liquidation_preference"]
            },
            {
                "section_id": "governance",
                "title": "Governance",
                "priority": 2,
                "required": True,
                "clauses": ["board_composition", "voting_rights", "protective_provisions"]
            },
            {
                "section_id": "economics",
                "title": "Economic Terms",
                "priority": 3,
                "required": True,
                "clauses": ["anti_dilution", "dividends", "participation_rights"]
            }
        ]
    
    def _get_nda_structure(self) -> List[Dict[str, Any]]:
        """Get standard NDA structure"""
        return [
            {
                "section_id": "definitions",
                "title": "Definitions",
                "priority": 1,
                "required": True,
                "clauses": ["definition_confidential", "definition_parties"]
            },
            {
                "section_id": "obligations",
                "title": "Confidentiality Obligations",
                "priority": 2,
                "required": True,
                "clauses": ["obligations", "exclusions", "permitted_use"]
            },
            {
                "section_id": "term_termination",
                "title": "Term and Termination",
                "priority": 3,
                "required": True,
                "clauses": ["term_duration", "return_information", "survival"]
            },
            {
                "section_id": "miscellaneous",
                "title": "Miscellaneous",
                "priority": 4,
                "required": True,
                "clauses": ["governing_law", "entire_agreement", "amendment"]
            }
        ]
    
    def _get_employment_structure(self) -> List[Dict[str, Any]]:
        """Get standard Employment Agreement structure"""
        return [
            {
                "section_id": "employment_terms",
                "title": "Employment Terms",
                "priority": 1,
                "required": True,
                "clauses": ["position", "duties", "compensation"]
            },
            {
                "section_id": "confidentiality",
                "title": "Confidentiality and IP",
                "priority": 2,
                "required": True,
                "clauses": ["confidentiality", "ip_assignment", "non_compete"]
            },
            {
                "section_id": "termination",
                "title": "Termination",
                "priority": 3,
                "required": True,
                "clauses": ["termination_grounds", "notice_period", "severance"]
            },
            {
                "section_id": "miscellaneous",
                "title": "Miscellaneous",
                "priority": 4,
                "required": True,
                "clauses": ["governing_law", "entire_agreement", "amendment"]
            }
        ]
    
    def _get_default_structure(self) -> List[Dict[str, Any]]:
        """Get default document structure"""
        return [
            {
                "section_id": "main_provisions",
                "title": "Main Provisions",
                "priority": 1,
                "required": True,
                "clauses": ["main_terms"]
            },
            {
                "section_id": "miscellaneous",
                "title": "Miscellaneous",
                "priority": 2,
                "required": True,
                "clauses": ["governing_law", "entire_agreement"]
            }
        ]
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for planning agent"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        # Need either template selection or structured data
        if not input_data.get("template_selection") and not input_data.get("structured_data"):
            return {"valid": False, "error": "Either template_selection or structured_data is required"}
        
        return {"valid": True}
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "validate_input", "create_structure", "plan_clauses", "assess_risks"] 