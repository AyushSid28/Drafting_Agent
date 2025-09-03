"""
Drafting Orchestrator
Coordinates the entire multi-agent legal document drafting workflow
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, AsyncGenerator
from agents.base_agent import BaseAgent, AgentType, AgentState, get_registry
from agents.drafting_intake_agent import DraftingIntakeAgent
from agents.template_selector_agent import TemplateSelectorAgent
from agents.drafting_planning_agent import DraftingPlanningAgent
from agents.clause_crafter_agent import ClauseCrafterAgent
from agents.drafting_compliance_agent import DraftingComplianceAgent
from agents.template_store import DocumentType, get_template_store
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)


class DraftingOrchestrator(BaseAgent):
    """Orchestrator for coordinating the multi-agent legal document drafting workflow"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        super().__init__(AgentType.ORCHESTRATOR, "DraftingOrchestrator")
        
        # Initialize all agents
        self.intake_agent = DraftingIntakeAgent()
        self.template_selector = TemplateSelectorAgent()
        self.planning_agent = DraftingPlanningAgent()
        self.clause_crafter = ClauseCrafterAgent()
        self.compliance_agent = DraftingComplianceAgent()
        
        # Register agents
        self.registry = get_registry()
        self.agent_ids = {
            "intake": self.registry.register_agent(self.intake_agent),
            "template_selector": self.registry.register_agent(self.template_selector),
            "planning": self.registry.register_agent(self.planning_agent),
            "clause_crafter": self.registry.register_agent(self.clause_crafter),
            "compliance": self.registry.register_agent(self.compliance_agent)
        }
        
        # Workflow configuration
        self.workflow_config = {
            "enable_parallel_execution": True,
            "quality_gates": True,
            "auto_retry_failed_steps": True,
            "max_retries": 2,
            "require_compliance_check": True,
            "compliance_threshold": 70.0,
            "enable_human_review": True
        }
        
        # Workflow stages
        self.workflow_stages = [
            "intake",
            "template_selection",
            "planning",
            "clause_generation",
            "document_assembly",
            "compliance_check",
            "finalization"
        ]
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for orchestrating the drafting workflow"""
        try:
            state.add_reasoning("Starting legal document drafting orchestration")
            
            input_data = state.input_data
            workflow_type = input_data.get("workflow_type", "full_document_generation")
            
            if workflow_type == "full_document_generation":
                result = await self._execute_full_workflow(input_data, state)
            elif workflow_type == "template_selection_only":
                result = await self._execute_template_selection_workflow(input_data, state)
            elif workflow_type == "compliance_check_only":
                result = await self._execute_compliance_workflow(input_data, state)
            else:
                raise ValueError(f"Unknown workflow type: {workflow_type}")
            
            state.output_data = result
            state.add_reasoning("Completed drafting orchestration")
            
            return state
            
        except Exception as e:
            state.add_error(f"Orchestration failed: {str(e)}")
            return state
    
    async def _execute_full_workflow(self, input_data: Dict[str, Any], 
                                   orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the complete document drafting workflow"""
        
        workflow_state = {
            "current_stage": "intake",
            "completed_stages": [],
            "agent_outputs": {},
            "quality_gates_passed": [],
            "human_interactions": [],
            "workflow_metadata": {
                "start_time": orchestrator_state.created_at.isoformat(),
                "workflow_type": "full_document_generation"
            }
        }
        
        try:
            # Stage 1: Data Intake
            orchestrator_state.add_reasoning("Stage 1: Starting data intake")
            intake_result = await self._execute_intake_stage(input_data, orchestrator_state)
            workflow_state["agent_outputs"]["intake"] = intake_result
            workflow_state["completed_stages"].append("intake")
            
            # Check if human input is required
            if intake_result.get("requires_human_input"):
                return await self._handle_human_input_required(intake_result, workflow_state)
            
            # Stage 2: Template Selection
            orchestrator_state.add_reasoning("Stage 2: Starting template selection")
            template_result = await self._execute_template_selection_stage(intake_result, orchestrator_state)
            workflow_state["agent_outputs"]["template_selection"] = template_result
            workflow_state["completed_stages"].append("template_selection")
            
            # Stage 3: Planning
            orchestrator_state.add_reasoning("Stage 3: Starting drafting planning")
            planning_result = await self._execute_planning_stage(intake_result, template_result, orchestrator_state)
            workflow_state["agent_outputs"]["planning"] = planning_result
            workflow_state["completed_stages"].append("planning")
            
            # Stage 4: Clause Generation
            orchestrator_state.add_reasoning("Stage 4: Starting clause generation")
            clause_result = await self._execute_clause_generation_stage(planning_result, intake_result, orchestrator_state)
            workflow_state["agent_outputs"]["clause_generation"] = clause_result
            workflow_state["completed_stages"].append("clause_generation")
            
            # Stage 5: Document Assembly
            orchestrator_state.add_reasoning("Stage 5: Starting document assembly")
            assembly_result = await self._execute_assembly_stage(clause_result, planning_result, template_result, orchestrator_state)
            workflow_state["agent_outputs"]["document_assembly"] = assembly_result
            workflow_state["completed_stages"].append("document_assembly")
            
            # Stage 6: Compliance Check
            if self.workflow_config["require_compliance_check"]:
                orchestrator_state.add_reasoning("Stage 6: Starting compliance check")
                compliance_result = await self._execute_compliance_stage(assembly_result, intake_result, orchestrator_state)
                workflow_state["agent_outputs"]["compliance"] = compliance_result
                workflow_state["completed_stages"].append("compliance_check")
                
                # Check compliance threshold
                compliance_score = compliance_result.get("compliance_score", 0)
                if compliance_score < self.workflow_config["compliance_threshold"]:
                    return await self._handle_compliance_failure(compliance_result, workflow_state)
            
            # Stage 7: Finalization
            orchestrator_state.add_reasoning("Stage 7: Starting finalization")
            final_result = await self._execute_finalization_stage(workflow_state, orchestrator_state)
            workflow_state["agent_outputs"]["finalization"] = final_result
            workflow_state["completed_stages"].append("finalization")
            
            # Complete workflow
            workflow_state["current_stage"] = "completed"
            workflow_state["workflow_metadata"]["end_time"] = orchestrator_state.created_at.isoformat()
            
            return {
                "workflow_status": "completed",
                "document": final_result["document"],
                "workflow_state": workflow_state,
                "summary": self._create_workflow_summary(workflow_state)
            }
            
        except Exception as e:
            orchestrator_state.add_error(f"Workflow execution failed at stage {workflow_state['current_stage']}: {str(e)}")
            workflow_state["current_stage"] = "failed"
            workflow_state["error"] = str(e)
            
            return {
                "workflow_status": "failed",
                "error": str(e),
                "workflow_state": workflow_state
            }
    
    async def _execute_intake_stage(self, input_data: Dict[str, Any], 
                                  orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the data intake stage"""
        
        # Prepare intake agent input
        intake_input = {
            "mode": input_data.get("mode", "batch"),
            "answers": input_data.get("answers", {}),
            "answered_questions": input_data.get("answered_questions", {})
        }
        
        # Create and execute intake agent state
        intake_state = self.intake_agent.create_state(intake_input)
        result_state = await self.intake_agent.execute(intake_state)
        
        # Store agent state
        self.registry.store_state(result_state)
        
        orchestrator_state.add_decision(
            "Data intake completed",
            f"Mode: {intake_input['mode']}, Status: {result_state.status.value}",
            result_state.confidence_score
        )
        
        return result_state.output_data
    
    async def _execute_template_selection_stage(self, intake_result: Dict[str, Any], 
                                              orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the template selection stage"""
        
        # Extract drafting context from intake result
        structured_data = intake_result.get("structured_data", {})
        document_type = structured_data.get("document_type")
        
        drafting_context = {
            "document_type": document_type,
            "jurisdiction": structured_data.get("jurisdiction", "Delaware"),
            "deal_parameters": {
                "purchase_price": structured_data.get("purchase_price"),
                "investment_amount": structured_data.get("investment_amount"),
                "valuation_cap": structured_data.get("valuation_cap")
            },
            "preferences": {
                "negotiation_stance": structured_data.get("negotiation_stance", "balanced")
            }
        }
        
        # Prepare template selector input
        selector_input = {
            "drafting_context": drafting_context
        }
        
        # Create and execute template selector state
        selector_state = self.template_selector.create_state(selector_input)
        result_state = await self.template_selector.execute(selector_state)
        
        # Store agent state
        self.registry.store_state(result_state)
        
        orchestrator_state.add_decision(
            "Template selection completed",
            f"Selected: {result_state.output_data.get('selected_template', {}).get('name', 'None')}",
            result_state.confidence_score
        )
        
        return result_state.output_data
    
    async def _execute_planning_stage(self, intake_result: Dict[str, Any],
                                    template_result: Dict[str, Any],
                                    orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the drafting planning stage"""
        
        # Prepare planning agent input
        planning_input = {
            "template_selection": template_result,
            "structured_data": intake_result.get("structured_data", {}),
            "document_context": {
                "workflow_type": "full_document_generation",
                "quality_requirements": "high"
            }
        }
        
        # Create and execute planning agent state
        planning_state = self.planning_agent.create_state(planning_input)
        result_state = await self.planning_agent.execute(planning_state)
        
        # Store agent state
        self.registry.store_state(result_state)
        
        orchestrator_state.add_decision(
            "Drafting planning completed",
            f"Sections: {result_state.output_data.get('planning_metadata', {}).get('total_sections', 0)}, "
            f"Clauses: {result_state.output_data.get('planning_metadata', {}).get('total_clauses', 0)}",
            result_state.confidence_score
        )
        
        return result_state.output_data
    
    async def _execute_clause_generation_stage(self, planning_result: Dict[str, Any],
                                             intake_result: Dict[str, Any],
                                             orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the clause generation stage"""
        
        clause_plan = planning_result.get("clause_plan", [])
        generation_sequence = planning_result.get("generation_sequence", [])
        variable_plan = planning_result.get("variable_plan", {})
        
        # Prepare clause generation parameters
        structured_data = intake_result.get("structured_data", {})
        
        # Prepare clause crafter input
        clause_input = {
            "clause_request": {
                "generation_type": "document_clauses",
                "document_type": planning_result.get("document_type"),
                "parameters": structured_data,
                "strategy": "hybrid",
                "clause_plan": clause_plan,
                "generation_sequence": generation_sequence,
                "variable_mapping": variable_plan.get("variable_mapping", {})
            }
        }
        
        # Create and execute clause crafter state
        clause_state = self.clause_crafter.create_state(clause_input)
        result_state = await self.clause_crafter.execute(clause_state)
        
        # Store agent state
        self.registry.store_state(result_state)
        
        orchestrator_state.add_decision(
            "Clause generation completed",
            f"Success: {result_state.output_data.get('success_count', 0)}/{result_state.output_data.get('total_clauses', 0)}",
            result_state.confidence_score
        )
        
        return result_state.output_data
    
    async def _execute_assembly_stage(self, clause_result: Dict[str, Any],
                                    planning_result: Dict[str, Any],
                                    template_result: Dict[str, Any],
                                    orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the document assembly stage"""
        
        orchestrator_state.add_reasoning("Assembling final document from generated clauses")
        
        # Safely get inputs with fallbacks
        clause_result = clause_result or {}
        planning_result = planning_result or {}
        template_result = template_result or {}
        
        # Get document structure from planning with fallback
        document_structure = planning_result.get("document_structure", [])
        generated_clauses = clause_result.get("generated_clauses", {})
        
        # If no document structure, create a basic fallback structure
        if not document_structure:
            document_structure = [
                {
                    "section_id": "fallback_section",
                    "title": "Document Content",
                    "clauses": list(generated_clauses.keys()) if generated_clauses else ["introduction"]
                }
            ]
        
        # Assemble document sections
        assembled_sections = []
        
        for section in document_structure:
            section_content = self._assemble_section(section, generated_clauses)
            assembled_sections.append(section_content)
        
        # Create final document with safe defaults
        document_content = self._create_final_document(
            assembled_sections, 
            template_result.get("selected_template", {}),
            planning_result
        )
        
        # Add metadata with safe defaults
        document_metadata = {
            "document_type": planning_result.get("document_type", "Legal Document"),
            "template_used": template_result.get("selected_template", {}).get("name", "Default"),
            "sections_count": len(assembled_sections),
            "clauses_count": len(generated_clauses),
            "generation_timestamp": orchestrator_state.created_at.isoformat(),
            "assembly_method": "multi_agent_orchestration"
        }
        
        assembly_result = {
            "document_content": document_content,
            "document_metadata": document_metadata,
            "assembled_sections": assembled_sections,
            "assembly_summary": {
                "total_sections": len(assembled_sections),
                "successful_clauses": clause_result.get("success_count", 0),
                "total_clauses": clause_result.get("total_clauses", 0)
            }
        }
        
        orchestrator_state.add_reasoning(f"Document assembly completed: {len(assembled_sections)} sections, {len(generated_clauses)} clauses")
        
        return assembly_result
    
    async def _execute_compliance_stage(self, assembly_result: Dict[str, Any],
                                       intake_result: Dict[str, Any],
                                       orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the compliance checking stage"""
        
        document_content = assembly_result.get("document_content", "")
        structured_data = intake_result.get("structured_data", {})
        
        # Prepare compliance agent input
        compliance_input = {
            "document_content": document_content,
            "document_type": structured_data.get("document_type"),
            "jurisdiction": structured_data.get("jurisdiction", "Delaware"),
            "context": {
                "transaction_value": structured_data.get("purchase_price") or structured_data.get("investment_amount"),
                "negotiation_stance": structured_data.get("negotiation_stance", "balanced")
            }
        }
        
        # Create and execute compliance agent state
        compliance_state = self.compliance_agent.create_state(compliance_input)
        result_state = await self.compliance_agent.execute(compliance_state)
        
        # Store agent state
        self.registry.store_state(result_state)
        
        orchestrator_state.add_decision(
            "Compliance check completed",
            f"Score: {result_state.output_data.get('compliance_score', 0)}/100, "
            f"Level: {result_state.output_data.get('compliance_level', 'unknown')}",
            result_state.confidence_score
        )
        
        return result_state.output_data
    
    async def _execute_finalization_stage(self, workflow_state: Dict[str, Any],
                                        orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute the document finalization stage"""
        
        # Safely get agent outputs with fallbacks
        assembly_result = workflow_state.get("agent_outputs", {}).get("document_assembly", {})
        compliance_result = workflow_state.get("agent_outputs", {}).get("compliance", {})
        
        # Create fallback document content if assembly failed
        if not assembly_result or not assembly_result.get("document_content"):
            document_content = "# DOCUMENT GENERATION FAILED\n\nThe document generation process encountered errors and could not complete successfully.\n\n**Recommended Actions:**\n- Review input parameters\n- Check system logs for detailed error information\n- Contact support if the issue persists\n\n*This is a fallback document due to processing failures.*"
            document_metadata = {
                "document_type": "Error Document",
                "generation_status": "failed",
                "template_used": "fallback"
            }
        else:
            document_content = assembly_result.get("document_content", "No content generated")
            document_metadata = assembly_result.get("document_metadata", {})
        
        # Create final document package with safe defaults
        final_document = {
            "content": document_content,
            "metadata": document_metadata,
            "quality_metrics": {
                "compliance_score": compliance_result.get("compliance_score", 0) if compliance_result else 0,
                "overall_confidence": self._calculate_overall_confidence(workflow_state),
                "generation_time": self._calculate_generation_time(workflow_state),
                "quality_level": self._determine_quality_level(workflow_state)
            },
            "workflow_summary": {
                "stages_completed": len(workflow_state.get("completed_stages", [])),
                "total_stages": len(self.workflow_stages),
                "agent_count": len(self.agent_ids),
                "human_interactions": len(workflow_state.get("human_interactions", []))
            }
        }
        
        # Add disclaimers and notices
        final_document["legal_disclaimers"] = self._generate_legal_disclaimers()
        
        orchestrator_state.add_reasoning("Document finalization completed with safe fallbacks")
        
        return {
            "document": final_document,
            "finalization_status": "completed",
            "ready_for_review": True
        }
    
    def _assemble_section(self, section: Dict[str, Any], 
                         generated_clauses: Dict[str, Any]) -> Dict[str, Any]:
        """Assemble a document section from generated clauses"""
        
        section_clauses = section.get("clauses", [])
        section_content_parts = []
        
        # Add section header
        section_title = section.get("title", "Untitled Section")
        section_content_parts.append(f"## {section_title}\n")
        
        # Add clauses to section
        for clause_type in section_clauses:
            if clause_type in generated_clauses:
                clause_data = generated_clauses[clause_type]
                if "error" not in clause_data:
                    clause_content = clause_data.get("content", "")
                    section_content_parts.append(clause_content)
                    section_content_parts.append("\n")
                else:
                    # Handle missing clause
                    section_content_parts.append(f"[CLAUSE GENERATION FAILED: {clause_type}]")
                    section_content_parts.append("\n")
        
        return {
            "section_id": section.get("section_id"),
            "title": section_title,
            "content": "\n".join(section_content_parts),
            "clause_count": len([c for c in section_clauses if c in generated_clauses and "error" not in generated_clauses[c]]),
            "total_clauses": len(section_clauses)
        }
    
    def _create_final_document(self, assembled_sections: List[Dict[str, Any]],
                              selected_template: Dict[str, Any],
                              planning_result: Dict[str, Any]) -> str:
        """Create the final assembled document"""
        
        # Safely handle None inputs
        assembled_sections = assembled_sections or []
        selected_template = selected_template or {}
        planning_result = planning_result or {}
        
        document_parts = []
        
        # Add document header with safe defaults
        document_type = planning_result.get("document_type", "Legal Document")
        if document_type:
            document_parts.append(f"# {str(document_type).upper().replace('_', ' ')}\n")
        else:
            document_parts.append("# LEGAL DOCUMENT\n")
        
        document_parts.append("**Generated by AI Legal Drafting System**\n")
        document_parts.append(f"**Template:** {selected_template.get('name', 'Custom')}\n")
        
        # Safely get generation date
        planning_metadata = planning_result.get('planning_metadata', {}) or {}
        generation_date = planning_metadata.get('generation_date', 'N/A')
        document_parts.append(f"**Date:** {generation_date}\n\n")
        
        # Add sections with error handling
        if assembled_sections:
            for section in assembled_sections:
                if section and isinstance(section, dict) and "content" in section:
                    document_parts.append(section["content"])
                    document_parts.append("\n")
                else:
                    document_parts.append("[SECTION CONTENT UNAVAILABLE]\n\n")
        else:
            document_parts.append("**No content could be generated due to processing errors.**\n")
            document_parts.append("Please review the input parameters and try again.\n\n")
        
        # Add footer
        document_parts.append("---\n")
        document_parts.append("*This document was generated using AI-assisted legal drafting technology.*\n")
        document_parts.append("*Professional legal review is recommended before execution.*\n")
        
        return "".join(document_parts)
    
    def _calculate_overall_confidence(self, workflow_state: Dict[str, Any]) -> float:
        """Calculate overall confidence across all agents"""
        agent_outputs = workflow_state.get("agent_outputs", {})
        confidences = []
        
        # Get confidence from each agent (if available)
        for agent_name, output in agent_outputs.items():
            if isinstance(output, dict) and "confidence_score" in output:
                confidences.append(output["confidence_score"])
        
        # Calculate weighted average (give more weight to critical agents)
        if confidences:
            weights = [0.2, 0.3, 0.2, 0.3]  # intake, template, planning, clause generation
            weights = weights[:len(confidences)]  # Adjust for available confidences
            
            if len(weights) != len(confidences):
                # Use equal weights if mismatch
                weights = [1.0 / len(confidences)] * len(confidences)
            
            weighted_confidence = sum(c * w for c, w in zip(confidences, weights))
            return weighted_confidence
        
        return 0.5  # Default if no confidence data
    
    def _calculate_generation_time(self, workflow_state: Dict[str, Any]) -> float:
        """Calculate total generation time"""
        metadata = workflow_state.get("workflow_metadata", {})
        start_time = metadata.get("start_time")
        end_time = metadata.get("end_time")
        
        if start_time and end_time:
            from datetime import datetime
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            return (end - start).total_seconds()
        
        return 0.0
    
    def _determine_quality_level(self, workflow_state: Dict[str, Any]) -> str:
        """Determine overall quality level"""
        compliance_result = workflow_state["agent_outputs"].get("compliance")
        if compliance_result:
            compliance_score = compliance_result.get("compliance_score", 0)
            if compliance_score >= 90:
                return "excellent"
            elif compliance_score >= 80:
                return "good"
            elif compliance_score >= 70:
                return "acceptable"
            else:
                return "needs_improvement"
        
        overall_confidence = self._calculate_overall_confidence(workflow_state)
        if overall_confidence >= 0.9:
            return "excellent"
        elif overall_confidence >= 0.8:
            return "good"
        elif overall_confidence >= 0.7:
            return "acceptable"
        else:
            return "needs_improvement"
    
    def _generate_legal_disclaimers(self) -> List[str]:
        """Generate appropriate legal disclaimers"""
        return [
            "This document was generated using artificial intelligence technology.",
            "The content should be reviewed by qualified legal counsel before use.",
            "No attorney-client relationship is created by the use of this system.",
            "Laws vary by jurisdiction and this document may require customization.",
            "The user assumes all responsibility for the accuracy and suitability of this document."
        ]
    
    def _create_workflow_summary(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of the workflow execution"""
        agent_outputs = workflow_state.get("agent_outputs", {})
        
        return {
            "workflow_type": "full_document_generation",
            "stages_completed": len(workflow_state.get("completed_stages", [])),
            "total_stages": len(self.workflow_stages),
            "success_rate": len(workflow_state.get("completed_stages", [])) / len(self.workflow_stages),
            "agent_performance": {
                agent: {"status": "completed" if agent in agent_outputs else "not_executed"}
                for agent in self.agent_ids.keys()
            },
            "overall_confidence": self._calculate_overall_confidence(workflow_state),
            "quality_level": self._determine_quality_level(workflow_state),
            "generation_time": self._calculate_generation_time(workflow_state)
        }
    
    # Workflow control methods
    async def _handle_human_input_required(self, intake_result: Dict[str, Any], 
                                         workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle case where human input is required"""
        workflow_state["current_stage"] = "awaiting_human_input"
        workflow_state["human_interactions"].append({
            "stage": "intake",
            "type": "input_required",
            "data": intake_result.get("human_feedback", {})
        })
        
        return {
            "workflow_status": "awaiting_human_input",
            "human_feedback_required": intake_result.get("human_feedback", {}),
            "workflow_state": workflow_state
        }
    
    async def _handle_compliance_failure(self, compliance_result: Dict[str, Any],
                                       workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle compliance check failure"""
        workflow_state["current_stage"] = "compliance_failed"
        
        return {
            "workflow_status": "compliance_failed",
            "compliance_issues": compliance_result,
            "workflow_state": workflow_state,
            "recommended_actions": compliance_result.get("next_steps", [])
        }
    
    # Alternative workflow methods
    async def _execute_template_selection_workflow(self, input_data: Dict[str, Any],
                                                 orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute template selection only workflow"""
        
        # Execute intake first
        intake_result = await self._execute_intake_stage(input_data, orchestrator_state)
        
        if intake_result.get("requires_human_input"):
            return {"workflow_status": "awaiting_human_input", "human_feedback_required": intake_result.get("human_feedback", {})}
        
        # Execute template selection
        template_result = await self._execute_template_selection_stage(intake_result, orchestrator_state)
        
        return {
            "workflow_status": "completed",
            "workflow_type": "template_selection_only",
            "template_selection": template_result,
            "intake_data": intake_result
        }
    
    async def _execute_compliance_workflow(self, input_data: Dict[str, Any],
                                         orchestrator_state: AgentState) -> Dict[str, Any]:
        """Execute compliance check only workflow"""
        
        document_content = input_data.get("document_content")
        if not document_content:
            raise ValueError("document_content is required for compliance workflow")
        
        # Execute compliance check
        compliance_input = {
            "document_content": document_content,
            "document_type": input_data.get("document_type"),
            "jurisdiction": input_data.get("jurisdiction", "Delaware"),
            "context": input_data.get("context", {})
        }
        
        compliance_state = self.compliance_agent.create_state(compliance_input)
        result_state = await self.compliance_agent.execute(compliance_state)
        
        return {
            "workflow_status": "completed",
            "workflow_type": "compliance_check_only",
            "compliance_result": result_state.output_data
        }
    
    # Streaming interface for real-time updates
    async def execute_streaming(self, input_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """Execute workflow with streaming updates"""
        
        # Initial status
        yield {
            "type": "workflow_started",
            "data": {
                "workflow_type": input_data.get("workflow_type", "full_document_generation"),
                "estimated_stages": len(self.workflow_stages)
            }
        }
        
        # Create orchestrator state
        orchestrator_state = self.create_state(input_data)
        
        try:
            # Execute workflow with streaming updates
            if input_data.get("workflow_type", "full_document_generation") == "full_document_generation":
                async for update in self._execute_full_workflow_streaming(input_data, orchestrator_state):
                    yield update
            else:
                # Non-streaming execution for other workflow types
                result = await self.execute(orchestrator_state)
                yield {
                    "type": "workflow_completed",
                    "data": result.output_data
                }
                
        except Exception as e:
            yield {
                "type": "workflow_failed",
                "data": {
                    "error": str(e),
                    "stage": "unknown"
                }
            }
    
    async def _execute_full_workflow_streaming(self, input_data: Dict[str, Any],
                                             orchestrator_state: AgentState) -> AsyncGenerator[Dict[str, Any], None]:
        """Execute full workflow with streaming updates"""
        
        current_stage = 1
        total_stages = len(self.workflow_stages)
        
        # Stage 1: Intake
        yield {
            "type": "stage_started",
            "data": {
                "stage": "intake",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Collecting and validating input data"
            }
        }
        
        intake_result = await self._execute_intake_stage(input_data, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "intake",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        if intake_result.get("requires_human_input"):
            yield {
                "type": "human_input_required",
                "data": intake_result.get("human_feedback", {})
            }
            return
        
        # Continue with remaining stages...
        current_stage += 1
        
        # Stage 2: Template Selection
        yield {
            "type": "stage_started",
            "data": {
                "stage": "template_selection",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Selecting optimal document template"
            }
        }
        
        template_result = await self._execute_template_selection_stage(intake_result, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "template_selection",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        # Stage 3: Planning
        current_stage += 1
        yield {
            "type": "stage_started",
            "data": {
                "stage": "planning",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Creating drafting strategy and document structure"
            }
        }
        
        planning_result = await self._execute_planning_stage(intake_result, template_result, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "planning",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        # Stage 4: Clause Generation
        current_stage += 1
        yield {
            "type": "stage_started",
            "data": {
                "stage": "clause_generation",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Generating individual clauses using templates and AI"
            }
        }
        
        clause_result = await self._execute_clause_generation_stage(planning_result, intake_result, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "clause_generation",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        # Stage 5: Document Assembly
        current_stage += 1
        yield {
            "type": "stage_started",
            "data": {
                "stage": "document_assembly",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Assembling clauses into complete document"
            }
        }
        
        assembly_result = await self._execute_assembly_stage(clause_result, planning_result, template_result, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "document_assembly",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        # Stage 6: Compliance Check
        current_stage += 1
        compliance_result = None
        if self.workflow_config["require_compliance_check"]:
            yield {
                "type": "stage_started",
                "data": {
                    "stage": "compliance_check",
                    "stage_number": current_stage,
                    "total_stages": total_stages,
                    "description": "Ensuring regulatory compliance and risk assessment"
                }
            }
            
            compliance_result = await self._execute_compliance_stage(assembly_result, intake_result, orchestrator_state)
            
            yield {
                "type": "stage_completed",
                "data": {
                    "stage": "compliance_check",
                    "stage_number": current_stage,
                    "total_stages": total_stages
                }
            }
            
            # Check compliance threshold
            compliance_score = compliance_result.get("compliance_score", 0)
            if compliance_score < self.workflow_config["compliance_threshold"]:
                yield {
                    "type": "compliance_failed",
                    "data": {
                        "compliance_score": compliance_score,
                        "threshold": self.workflow_config["compliance_threshold"],
                        "issues": compliance_result.get("compliance_issues", [])
                    }
                }
                return
        
        # Stage 7: Finalization
        current_stage += 1
        yield {
            "type": "stage_started",
            "data": {
                "stage": "finalization",
                "stage_number": current_stage,
                "total_stages": total_stages,
                "description": "Final document review and quality assurance"
            }
        }
        
        # Create workflow state for finalization
        workflow_state = {
            "agent_outputs": {
                "intake": intake_result,
                "template_selection": template_result,
                "planning": planning_result,
                "clause_generation": clause_result,
                "document_assembly": assembly_result,
                "compliance": compliance_result
            },
            "completed_stages": ["intake", "template_selection", "planning", "clause_generation", "document_assembly", "compliance_check", "finalization"]
        }
        
        finalization_result = await self._execute_finalization_stage(workflow_state, orchestrator_state)
        
        yield {
            "type": "stage_completed",
            "data": {
                "stage": "finalization",
                "stage_number": current_stage,
                "total_stages": total_stages
            }
        }
        
        # Final completion
        yield {
            "type": "workflow_completed",
            "data": {
                "document": finalization_result.get("document", "Generated document would be here"),
                "summary": finalization_result.get("summary", "Workflow completed successfully"),
                "workflow_metadata": {
                    "stages_completed": current_stage,
                    "total_stages": total_stages,
                    "overall_confidence": finalization_result.get("overall_confidence", 0.8),
                    "quality_level": finalization_result.get("quality_level", "good")
                }
            }
        }
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for orchestrator"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        workflow_type = input_data.get("workflow_type", "full_document_generation")
        if workflow_type not in ["full_document_generation", "template_selection_only", "compliance_check_only"]:
            return {"valid": False, "error": "Invalid workflow_type"}
        
        return {"valid": True}
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "execute_streaming", "validate_input", "get_workflow_status"] 