"""
Clause Crafter Agent
Generates individual clauses intelligently using templates and AI
"""

import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from agents.base_agent import BaseAgent, AgentType, AgentState
from agents.template_store import TemplateStore, ClauseTemplate, DocumentType, get_template_store
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)


class ClauseCrafterAgent(BaseAgent):
    """Agent for generating individual clauses using templates and AI"""
    
    def __init__(self, template_store: Optional[TemplateStore] = None, llm_service: Optional[LLMService] = None):
        super().__init__(AgentType.CLAUSE_CRAFTER, "ClauseCrafterAgent")
        self.template_store = template_store or get_template_store()
        self.llm_service = llm_service or LLMService()
        
        # Clause generation strategies
        self.generation_strategies = {
            "template_based": self._generate_clause_from_template,
            "ai_assisted": self._generate_clause_with_ai,
            "hybrid": self._generate_clause_hybrid
        }
        
        # Standard clause categories and their priorities
        self.clause_categories = {
            "purchase_sale": {"priority": 1, "required": True},
            "purchase_price": {"priority": 2, "required": True},
            "representations": {"priority": 3, "required": True},
            "warranties": {"priority": 4, "required": True},
            "indemnification": {"priority": 5, "required": False},
            "closing_conditions": {"priority": 6, "required": True},
            "covenants": {"priority": 7, "required": False},
            "termination": {"priority": 8, "required": False},
            "governing_law": {"priority": 9, "required": True},
            "dispute_resolution": {"priority": 10, "required": False}
        }
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for clause generation"""
        try:
            state.add_reasoning("Starting clause generation process")
            
            input_data = state.input_data
            clause_request = input_data.get("clause_request", {})
            
            # Determine generation approach
            generation_type = clause_request.get("generation_type", "hybrid")
            
            if generation_type == "single_clause":
                # Generate a single clause
                result = await self._generate_single_clause(clause_request, state)
            elif generation_type == "clause_set":
                # Generate a set of related clauses
                result = await self._generate_clause_set(clause_request, state)
            elif generation_type == "document_clauses":
                # Generate all clauses for a document
                result = await self._generate_document_clauses(clause_request, state)
            else:
                raise ValueError(f"Unknown generation type: {generation_type}")
            
            state.output_data = result
            state.add_reasoning("Completed clause generation process")
            
            return state
            
        except Exception as e:
            state.add_error(f"Clause generation failed: {str(e)}")
            return state
    
    async def _generate_single_clause(self, clause_request: Dict[str, Any], 
                                    state: AgentState) -> Dict[str, Any]:
        """Generate a single clause based on request"""
        clause_type = clause_request.get("clause_type")
        if not clause_type:
            raise ValueError("clause_type is required for single clause generation")
        
        document_type = clause_request.get("document_type", DocumentType.SPA)
        parameters = clause_request.get("parameters", {})
        strategy = clause_request.get("strategy", "hybrid")
        
        state.add_reasoning(f"Generating single clause: {clause_type}")
        
        # Generate the clause
        clause_result = await self._generate_clause(
            clause_type, document_type, parameters, strategy, state
        )
        
        return {
            "generation_type": "single_clause",
            "clause_type": clause_type,
            "clause_result": clause_result,
            "generation_strategy": strategy
        }
    
    async def _generate_clause_set(self, clause_request: Dict[str, Any], 
                                 state: AgentState) -> Dict[str, Any]:
        """Generate a set of related clauses"""
        clause_types = clause_request.get("clause_types", [])
        if not clause_types:
            raise ValueError("clause_types list is required for clause set generation")
        
        document_type = clause_request.get("document_type", DocumentType.SPA)
        parameters = clause_request.get("parameters", {})
        strategy = clause_request.get("strategy", "hybrid")
        
        state.add_reasoning(f"Generating clause set: {clause_types}")
        
        generated_clauses = {}
        
        for clause_type in clause_types:
            try:
                clause_result = await self._generate_clause(
                    clause_type, document_type, parameters, strategy, state
                )
                generated_clauses[clause_type] = clause_result
                
            except Exception as e:
                state.add_warning(f"Failed to generate clause {clause_type}: {str(e)}")
                generated_clauses[clause_type] = {"error": str(e)}
        
        return {
            "generation_type": "clause_set",
            "clause_types": clause_types,
            "generated_clauses": generated_clauses,
            "generation_strategy": strategy,
            "success_count": len([c for c in generated_clauses.values() if "error" not in c])
        }
    
    async def _generate_document_clauses(self, clause_request: Dict[str, Any], 
                                       state: AgentState) -> Dict[str, Any]:
        """Generate all necessary clauses for a document type"""
        document_type = clause_request.get("document_type", DocumentType.SPA)
        parameters = clause_request.get("parameters", {})
        strategy = clause_request.get("strategy", "hybrid")
        
        state.add_reasoning(f"Generating all clauses for {document_type.value}")
        
        # Get standard clauses for this document type
        standard_clauses = self._get_standard_clauses_for_document(document_type)
        
        # Generate each clause
        generated_clauses = {}
        generation_order = []
        
        # Sort clauses by priority
        sorted_clauses = sorted(standard_clauses.items(), key=lambda x: x[1]["priority"])
        
        for clause_type, clause_info in sorted_clauses:
            try:
                state.add_reasoning(f"Generating clause: {clause_type}")
                
                clause_result = await self._generate_clause(
                    clause_type, document_type, parameters, strategy, state
                )
                
                generated_clauses[clause_type] = clause_result
                generation_order.append(clause_type)
                
                # Add to decision log
                state.add_decision(
                    f"Generated {clause_type} clause",
                    f"Strategy: {strategy}, Required: {clause_info['required']}",
                    clause_result.get("confidence", 0.0)
                )
                
            except Exception as e:
                error_msg = f"Failed to generate clause {clause_type}: {str(e)}"
                if clause_info.get("required", False):
                    state.add_error(error_msg)
                else:
                    state.add_warning(error_msg)
                
                generated_clauses[clause_type] = {"error": str(e)}
        
        return {
            "generation_type": "document_clauses",
            "document_type": document_type.value,
            "generated_clauses": generated_clauses,
            "generation_order": generation_order,
            "generation_strategy": strategy,
            "success_count": len([c for c in generated_clauses.values() if "error" not in c]),
            "total_clauses": len(standard_clauses)
        }
    
    async def _generate_clause(self, clause_type: str, document_type: DocumentType, 
                             parameters: Dict[str, Any], strategy: str, 
                             state: AgentState) -> Dict[str, Any]:
        """Generate a single clause using the specified strategy"""
        
        # Get generation function
        generation_func = self.generation_strategies.get(strategy, self._generate_clause_hybrid)
        
        # Generate the clause
        clause_result = await generation_func(clause_type, document_type, parameters, state)
        
        # Add metadata
        clause_result["clause_type"] = clause_type
        clause_result["document_type"] = document_type.value
        clause_result["generation_strategy"] = strategy
        clause_result["generation_timestamp"] = state.created_at.isoformat()
        
        return clause_result
    
    async def _generate_clause_from_template(self, clause_type: str, document_type: DocumentType, 
                                           parameters: Dict[str, Any], state: AgentState) -> Dict[str, Any]:
        """Generate clause using template-based approach"""
        # Find template clause
        template_clause = self._find_template_clause(clause_type, document_type)
        
        if not template_clause:
            raise ValueError(f"No template found for clause type: {clause_type}")
        
        # Substitute variables in template
        clause_content = self._substitute_variables(template_clause.content, parameters)
        
        return {
            "content": clause_content,
            "template_id": template_clause.clause_id,
            "template_source": "template_store",
            "variables_used": template_clause.variables,
            "risk_level": template_clause.risk_level.value,
            "confidence": 0.8,
            "customization_notes": template_clause.customization_notes
        }
    
    async def _generate_clause_with_ai(self, clause_type: str, document_type: DocumentType, 
                                     parameters: Dict[str, Any], state: AgentState) -> Dict[str, Any]:
        """Generate clause using AI-assisted approach"""
        # Prepare generation parameters
        generation_params = {
            "clause_type": clause_type,
            "document_type": document_type.value,
            **parameters
        }
        
        # Generate using OpenAI
        ai_result = await self.llm_service.generate_legal_content(
            "clause_crafter", "clause", generation_params
        )
        
        if "error" in ai_result:
            raise ValueError(f"AI generation failed: {ai_result['error']}")
        
        # Parse AI response
        clause_content = ai_result["content"]
        
        # Extract variables and analyze
        variables = self._extract_variables(clause_content)
        risk_assessment = self._assess_clause_risk(clause_content, clause_type)
        
        return {
            "content": clause_content,
            "source": "ai_generated",
            "model": ai_result.get("model", "unknown"),
            "variables_used": variables,
            "risk_level": risk_assessment["risk_level"],
            "risk_factors": risk_assessment["risk_factors"],
            "confidence": 0.7,
            "ai_metadata": {
                "usage": ai_result.get("usage"),
                "finish_reason": ai_result.get("finish_reason")
            }
        }
    
    async def _generate_clause_hybrid(self, clause_type: str, document_type: DocumentType, 
                                    parameters: Dict[str, Any], state: AgentState) -> Dict[str, Any]:
        """Generate clause using hybrid approach (template + AI refinement)"""
        # First, try template-based generation
        template_result = None
        try:
            template_result = await self._generate_clause_from_template(
                clause_type, document_type, parameters, state
            )
        except Exception as e:
            state.add_warning(f"Template generation failed for {clause_type}: {str(e)}")
        
        # If template exists, use it as a base and refine with AI
        if template_result:
            # Refine the template with AI
            refinement_params = {
                "clause_type": clause_type,
                "document_type": document_type.value,
                "base_clause": template_result["content"],
                "customization_request": "Please review and refine this clause based on the parameters",
                **parameters
            }
            
            try:
                ai_result = await self.llm_service.generate_legal_content(
                    "clause_crafter", "clause", refinement_params
                )
                
                if "error" not in ai_result:
                    # Use refined version
                    refined_content = ai_result["content"]
                    
                    return {
                        "content": refined_content,
                        "source": "hybrid_template_ai",
                        "template_id": template_result["template_id"],
                        "model": ai_result.get("model", "unknown"),
                        "variables_used": self._extract_variables(refined_content),
                        "risk_level": template_result["risk_level"],
                        "confidence": 0.85,
                        "refinement_applied": True
                    }
                else:
                    # AI refinement failed, use template
                    template_result["refinement_attempted"] = True
                    template_result["refinement_error"] = ai_result["error"]
                    return template_result
                    
            except Exception as e:
                state.add_warning(f"AI refinement failed for {clause_type}: {str(e)}")
                template_result["refinement_attempted"] = True
                template_result["refinement_error"] = str(e)
                return template_result
        
        # No template available, use pure AI generation
        else:
            return await self._generate_clause_with_ai(clause_type, document_type, parameters, state)
    
    def _find_template_clause(self, clause_type: str, document_type: DocumentType) -> Optional[ClauseTemplate]:
        """Find template clause for the given type and document type"""
        # Search for exact match
        for clause_id, clause_template in self.template_store.clause_templates.items():
            if (clause_template.category == clause_type and 
                document_type in clause_template.document_types):
                return clause_template
        
        # Search for partial match
        for clause_id, clause_template in self.template_store.clause_templates.items():
            if clause_type in clause_template.category and document_type in clause_template.document_types:
                return clause_template
        
        return None
    
    def _substitute_variables(self, template_content: str, parameters: Dict[str, Any]) -> str:
        """Substitute variables in template content"""
        content = template_content
        
        # Find all variables in the template (format: [VARIABLE_NAME])
        variables = re.findall(r'\[([A-Z_]+)\]', content)
        
        for variable in variables:
            # Look for the variable in parameters (case-insensitive)
            value = None
            for param_key, param_value in parameters.items():
                if param_key.upper() == variable or param_key.lower() == variable.lower():
                    value = str(param_value)
                    break
            
            if value:
                content = content.replace(f'[{variable}]', value)
            else:
                # Keep placeholder if no value found
                content = content.replace(f'[{variable}]', f'[{variable}]')
        
        return content
    
    def _extract_variables(self, content: str) -> List[str]:
        """Extract variable placeholders from content"""
        return re.findall(r'\[([A-Z_]+)\]', content)
    
    def _assess_clause_risk(self, content: str, clause_type: str) -> Dict[str, Any]:
        """Assess risk level of a clause"""
        # Basic risk assessment based on content and type
        risk_factors = []
        
        # High-risk patterns
        high_risk_patterns = [
            r'unlimited\s+liability',
            r'personal\s+guarantee',
            r'liquidated\s+damages',
            r'specific\s+performance',
            r'indemnify.*all.*losses',
            r'broadly\s+interpreted'
        ]
        
        # Medium-risk patterns
        medium_risk_patterns = [
            r'reasonable\s+efforts',
            r'commercially\s+reasonable',
            r'material\s+adverse',
            r'satisfactory\s+to'
        ]
        
        risk_level = "low"
        
        for pattern in high_risk_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                risk_factors.append(f"High-risk pattern: {pattern}")
                risk_level = "high"
        
        if risk_level != "high":
            for pattern in medium_risk_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    risk_factors.append(f"Medium-risk pattern: {pattern}")
                    risk_level = "medium"
        
        # Clause-specific risk assessment
        if clause_type == "indemnification":
            if "cap" not in content.lower():
                risk_factors.append("Indemnification without cap")
                risk_level = "high"
        
        return {
            "risk_level": risk_level,
            "risk_factors": risk_factors
        }
    
    def _get_standard_clauses_for_document(self, document_type: DocumentType) -> Dict[str, Dict[str, Any]]:
        """Get standard clauses required for a document type"""
        if document_type == DocumentType.SPA:
            return {
                "purchase_sale": {"priority": 1, "required": True},
                "purchase_price": {"priority": 2, "required": True},
                "representations": {"priority": 3, "required": True},
                "warranties": {"priority": 4, "required": True},
                "indemnification": {"priority": 5, "required": True},
                "closing_conditions": {"priority": 6, "required": True},
                "covenants": {"priority": 7, "required": False},
                "termination": {"priority": 8, "required": False},
                "governing_law": {"priority": 9, "required": True},
                "dispute_resolution": {"priority": 10, "required": False}
            }
        
        elif document_type == DocumentType.SAFE:
            return {
                "investment_amount": {"priority": 1, "required": True},
                "valuation_cap": {"priority": 2, "required": True},
                "discount_rate": {"priority": 3, "required": False},
                "conversion_provisions": {"priority": 4, "required": True},
                "pro_rata_rights": {"priority": 5, "required": False},
                "governing_law": {"priority": 6, "required": True}
            }
        
        elif document_type == DocumentType.NDA:
            return {
                "definition_confidential": {"priority": 1, "required": True},
                "obligations": {"priority": 2, "required": True},
                "exclusions": {"priority": 3, "required": True},
                "term_duration": {"priority": 4, "required": True},
                "return_information": {"priority": 5, "required": True},
                "governing_law": {"priority": 6, "required": True}
            }
        
        # Default clause set
        return {
            "main_provisions": {"priority": 1, "required": True},
            "governing_law": {"priority": 2, "required": True}
        }
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for clause crafter"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        clause_request = input_data.get("clause_request")
        if not clause_request:
            return {"valid": False, "error": "clause_request is required"}
        
        generation_type = clause_request.get("generation_type")
        if generation_type not in ["single_clause", "clause_set", "document_clauses"]:
            return {"valid": False, "error": "Invalid generation_type"}
        
        # Validate based on generation type
        if generation_type == "single_clause":
            if not clause_request.get("clause_type"):
                return {"valid": False, "error": "clause_type is required for single_clause"}
        
        elif generation_type == "clause_set":
            if not clause_request.get("clause_types"):
                return {"valid": False, "error": "clause_types is required for clause_set"}
        
        elif generation_type == "document_clauses":
            if not clause_request.get("document_type"):
                return {"valid": False, "error": "document_type is required for document_clauses"}
        
        return {"valid": True}
    
    async def calculate_confidence(self, state: AgentState) -> float:
        """Calculate confidence based on generation success and quality"""
        if state.status.name != "COMPLETED":
            return 0.0
        
        output_data = state.output_data
        
        # For single clause
        if output_data.get("generation_type") == "single_clause":
            clause_result = output_data.get("clause_result", {})
            return clause_result.get("confidence", 0.5)
        
        # For clause set or document clauses
        elif output_data.get("generation_type") in ["clause_set", "document_clauses"]:
            success_count = output_data.get("success_count", 0)
            total_count = output_data.get("total_clauses", len(output_data.get("generated_clauses", {})))
            
            if total_count == 0:
                return 0.0
            
            success_rate = success_count / total_count
            
            # Calculate average confidence of successful clauses
            generated_clauses = output_data.get("generated_clauses", {})
            total_confidence = 0.0
            confident_clauses = 0
            
            for clause_result in generated_clauses.values():
                if "error" not in clause_result:
                    total_confidence += clause_result.get("confidence", 0.5)
                    confident_clauses += 1
            
            avg_confidence = total_confidence / confident_clauses if confident_clauses > 0 else 0.5
            
            # Combine success rate and average confidence
            return (success_rate * 0.7) + (avg_confidence * 0.3)
        
        return 0.5
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "validate_input", "generate_clause", "assess_risk", "substitute_variables"] 