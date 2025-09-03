"""
Template Selector Agent
Selects optimal document template based on context using multi-criteria scoring
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from agents.base_agent import BaseAgent, AgentType, AgentState
from agents.template_store import TemplateStore, DocumentTemplate, DocumentType, ComplexityLevel, get_template_store

logger = logging.getLogger(__name__)


class TemplateSelectorAgent(BaseAgent):
    """Agent for intelligent template selection using multi-criteria scoring"""
    
    def __init__(self, template_store: Optional[TemplateStore] = None):
        super().__init__(AgentType.TEMPLATE_SELECTOR, "TemplateSelectorAgent")
        self.template_store = template_store or get_template_store()
        
        # Scoring weights for template selection criteria
        self.scoring_weights = {
            "jurisdiction_match": 30.0,      # Legal jurisdiction compatibility
            "document_type_match": 25.0,     # Document type alignment
            "complexity_alignment": 20.0,    # Complexity level match
            "source_quality": 15.0,          # Template source reputation
            "template_freshness": 5.0,       # Recent updates
            "persona_alignment": 5.0         # Negotiation stance fit
        }
        
        # Persona preferences for template selection
        self.persona_preferences = {
            "founder_friendly": {
                "preferred_sources": ["Y Combinator", "Founder-friendly templates"],
                "avoid_clauses": ["broad_indemnification", "unlimited_liability"],
                "prefer_complexity": ComplexityLevel.SIMPLE
            },
            "investor_friendly": {
                "preferred_sources": ["Big Law firms", "Investor templates", "Cooley LLP"],
                "prefer_clauses": ["broad_investor_protection", "information_rights"],
                "prefer_complexity": ComplexityLevel.COMPLEX
            },
            "balanced": {
                "preferred_sources": ["NVCA", "Standard Form"],
                "prefer_complexity": ComplexityLevel.STANDARD
            }
        }
        
        # Source quality ratings
        self.source_quality_ratings = {
            "Y Combinator": 95,
            "Cooley LLP": 90,
            "NVCA": 85,
            "Big Law firms": 85,
            "Standard Form": 75,
            "Internal": 70,
            "Unknown": 50
        }
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for template selection"""
        try:
            state.add_reasoning("Starting intelligent template selection process")
            
            input_data = state.input_data
            drafting_context = input_data.get("drafting_context", {})
            
            # Extract key selection criteria
            criteria = await self._extract_selection_criteria(drafting_context, state)
            
            # Find candidate templates
            candidates = await self._find_candidate_templates(criteria, state)
            
            if not candidates:
                state.add_error("No suitable templates found for the given criteria")
                return state
            
            # Score and rank templates
            scored_templates = await self._score_templates(candidates, criteria, state)
            
            # Select best template
            selection_result = await self._make_selection(scored_templates, criteria, state)
            
            state.output_data = selection_result
            state.add_reasoning("Completed template selection process")
            
            return state
            
        except Exception as e:
            state.add_error(f"Template selection failed: {str(e)}")
            return state
    
    async def _extract_selection_criteria(self, drafting_context: Dict[str, Any], 
                                        state: AgentState) -> Dict[str, Any]:
        """Extract and standardize selection criteria from drafting context"""
        criteria = {}
        
        # Document type
        document_type_str = drafting_context.get("document_type")
        if document_type_str:
            try:
                if isinstance(document_type_str, str):
                    document_type_str = document_type_str.lower()
                    mapping = {
                        "spa": DocumentType.SPA,
                        "share purchase agreement": DocumentType.SPA,
                        "safe": DocumentType.SAFE,
                        "term sheet": DocumentType.TERM_SHEET,
                        "nda": DocumentType.NDA,
                        "employment": DocumentType.EMPLOYMENT
                    }
                    criteria["document_type"] = mapping.get(document_type_str, DocumentType.SPA)
                else:
                    criteria["document_type"] = document_type_str
            except Exception as e:
                state.add_warning(f"Could not parse document type: {document_type_str}")
                criteria["document_type"] = DocumentType.SPA
        else:
            criteria["document_type"] = DocumentType.SPA
        
        # Jurisdiction
        criteria["jurisdiction"] = drafting_context.get("jurisdiction", "Delaware")
        
        # Deal parameters for complexity assessment
        deal_params = drafting_context.get("deal_parameters", {})
        criteria["deal_size"] = self._extract_deal_size(deal_params)
        criteria["complexity_level"] = self._assess_complexity(deal_params, criteria["document_type"])
        
        # Preferences
        preferences = drafting_context.get("preferences", {})
        criteria["negotiation_stance"] = preferences.get("negotiation_stance", "balanced")
        criteria["required_features"] = preferences.get("required_features", [])
        criteria["avoid_features"] = preferences.get("avoid_features", [])
        
        # Context factors
        criteria["urgency"] = drafting_context.get("urgency", "normal")
        criteria["customization_tolerance"] = preferences.get("customization_tolerance", "medium")
        
        state.add_reasoning(f"Extracted selection criteria: {criteria}")
        
        return criteria
    
    def _extract_deal_size(self, deal_params: Dict[str, Any]) -> float:
        """Extract and normalize deal size from parameters"""
        # Try various parameter names for deal size
        size_fields = ["purchase_price", "investment_amount", "transaction_value", "deal_value"]
        
        for field in size_fields:
            if field in deal_params:
                value = deal_params[field]
                try:
                    # Remove currency symbols and commas, extract number
                    import re
                    if isinstance(value, str):
                        numeric = re.sub(r'[^\d.]', '', value)
                        return float(numeric) if numeric else 0.0
                    elif isinstance(value, (int, float)):
                        return float(value)
                except ValueError:
                    continue
        
        return 0.0
    
    def _assess_complexity(self, deal_params: Dict[str, Any], document_type: DocumentType) -> ComplexityLevel:
        """Assess transaction complexity based on parameters"""
        deal_size = self._extract_deal_size(deal_params)
        
        # Complexity thresholds by document type
        complexity_thresholds = {
            DocumentType.SPA: {
                ComplexityLevel.SIMPLE: 1_000_000,     # Under $1M
                ComplexityLevel.STANDARD: 10_000_000,  # $1M - $10M
                ComplexityLevel.COMPLEX: float('inf')   # Over $10M
            },
            DocumentType.SAFE: {
                ComplexityLevel.SIMPLE: 500_000,       # Under $500K
                ComplexityLevel.STANDARD: 2_000_000,   # $500K - $2M
                ComplexityLevel.COMPLEX: float('inf')   # Over $2M
            },
            DocumentType.TERM_SHEET: {
                ComplexityLevel.SIMPLE: 1_000_000,
                ComplexityLevel.STANDARD: 20_000_000,
                ComplexityLevel.COMPLEX: float('inf')
            }
        }
        
        thresholds = complexity_thresholds.get(document_type, {
            ComplexityLevel.SIMPLE: 1_000_000,
            ComplexityLevel.STANDARD: 10_000_000,
            ComplexityLevel.COMPLEX: float('inf')
        })
        
        if deal_size < thresholds[ComplexityLevel.SIMPLE]:
            return ComplexityLevel.SIMPLE
        elif deal_size < thresholds[ComplexityLevel.STANDARD]:
            return ComplexityLevel.STANDARD
        else:
            return ComplexityLevel.COMPLEX
    
    async def _find_candidate_templates(self, criteria: Dict[str, Any], 
                                      state: AgentState) -> List[DocumentTemplate]:
        """Find candidate templates based on basic criteria"""
        document_type = criteria["document_type"]
        
        # Get all templates for the document type
        candidates = self.template_store.get_document_templates_by_type(document_type)
        
        state.add_reasoning(f"Found {len(candidates)} candidate templates for {document_type.value}")
        
        if not candidates:
            # Try to find compatible templates from related document types
            fallback_candidates = await self._find_fallback_templates(criteria, state)
            if fallback_candidates:
                state.add_warning(f"Using fallback templates due to no direct matches")
                candidates = fallback_candidates
        
        return candidates
    
    async def _find_fallback_templates(self, criteria: Dict[str, Any], 
                                     state: AgentState) -> List[DocumentTemplate]:
        """Find fallback templates when no direct matches exist"""
        # Define document type compatibility
        compatibility_map = {
            DocumentType.SPA: [DocumentType.TERM_SHEET],  # Term sheets can inform SPAs
            DocumentType.TERM_SHEET: [DocumentType.SPA],
            DocumentType.SAFE: [],  # SAFE is quite specific
            DocumentType.NDA: [],   # NDA is specific
            DocumentType.EMPLOYMENT: []  # Employment is specific
        }
        
        document_type = criteria["document_type"]
        compatible_types = compatibility_map.get(document_type, [])
        
        fallback_candidates = []
        for compatible_type in compatible_types:
            candidates = self.template_store.get_document_templates_by_type(compatible_type)
            fallback_candidates.extend(candidates)
        
        return fallback_candidates
    
    async def _score_templates(self, candidates: List[DocumentTemplate], 
                             criteria: Dict[str, Any], state: AgentState) -> List[Tuple[DocumentTemplate, float, Dict[str, float]]]:
        """Score templates using multi-criteria evaluation"""
        scored_templates = []
        
        for template in candidates:
            scores = {}
            
            # Jurisdiction match
            scores["jurisdiction_match"] = self._score_jurisdiction_match(template, criteria)
            
            # Document type match
            scores["document_type_match"] = self._score_document_type_match(template, criteria)
            
            # Complexity alignment
            scores["complexity_alignment"] = self._score_complexity_alignment(template, criteria)
            
            # Source quality
            scores["source_quality"] = self._score_source_quality(template)
            
            # Template freshness
            scores["template_freshness"] = self._score_template_freshness(template)
            
            # Persona alignment
            scores["persona_alignment"] = self._score_persona_alignment(template, criteria)
            
            # Calculate weighted total score
            total_score = sum(
                scores[criterion] * (self.scoring_weights[criterion] / 100.0)
                for criterion in scores
            )
            
            scored_templates.append((template, total_score, scores))
        
        # Sort by score (highest first)
        scored_templates.sort(key=lambda x: x[1], reverse=True)
        
        state.add_reasoning(f"Scored {len(scored_templates)} templates")
        
        return scored_templates
    
    def _score_jurisdiction_match(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> float:
        """Score jurisdiction compatibility"""
        template_jurisdiction = template.jurisdiction.lower()
        required_jurisdiction = criteria.get("jurisdiction", "").lower()
        
        if template_jurisdiction == required_jurisdiction:
            return 100.0
        elif "general" in template_jurisdiction or template_jurisdiction == "":
            return 80.0  # General templates are somewhat compatible
        elif required_jurisdiction in template_jurisdiction or template_jurisdiction in required_jurisdiction:
            return 60.0  # Partial match
        else:
            return 20.0  # No match but still usable with modifications
    
    def _score_document_type_match(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> float:
        """Score document type alignment"""
        if template.document_type == criteria["document_type"]:
            return 100.0
        else:
            # Penalty for different document types
            return 10.0
    
    def _score_complexity_alignment(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> float:
        """Score complexity level alignment"""
        template_complexity = template.complexity_level
        required_complexity = criteria.get("complexity_level", ComplexityLevel.STANDARD)
        
        if template_complexity == required_complexity:
            return 100.0
        elif abs(self._complexity_to_number(template_complexity) - self._complexity_to_number(required_complexity)) == 1:
            return 70.0  # One level off
        else:
            return 40.0  # Two levels off
    
    def _complexity_to_number(self, complexity: ComplexityLevel) -> int:
        """Convert complexity to number for comparison"""
        mapping = {
            ComplexityLevel.SIMPLE: 1,
            ComplexityLevel.STANDARD: 2,
            ComplexityLevel.COMPLEX: 3
        }
        return mapping.get(complexity, 2)
    
    def _score_source_quality(self, template: DocumentTemplate) -> float:
        """Score based on template source quality"""
        source = template.source
        return self.source_quality_ratings.get(source, 50)
    
    def _score_template_freshness(self, template: DocumentTemplate) -> float:
        """Score based on how recently the template was updated"""
        from datetime import datetime, timedelta
        
        now = datetime.now()
        updated_at = template.updated_at
        
        days_old = (now - updated_at).days
        
        if days_old <= 30:
            return 100.0  # Very fresh
        elif days_old <= 90:
            return 80.0   # Recent
        elif days_old <= 365:
            return 60.0   # Somewhat old
        else:
            return 40.0   # Old but usable
    
    def _score_persona_alignment(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> float:
        """Score persona/negotiation stance alignment"""
        template_persona = template.persona_alignment
        required_persona = criteria.get("negotiation_stance", "balanced")
        
        if template_persona == required_persona:
            return 100.0
        elif template_persona == "balanced" or required_persona == "balanced":
            return 80.0  # Balanced is usually acceptable
        else:
            return 50.0  # Different persona but still usable
    
    async def _make_selection(self, scored_templates: List[Tuple[DocumentTemplate, float, Dict[str, float]]], 
                            criteria: Dict[str, Any], state: AgentState) -> Dict[str, Any]:
        """Make final template selection and prepare result"""
        if not scored_templates:
            return {
                "error": "No templates available for selection",
                "selection_status": "failed"
            }
        
        # Get the best template
        best_template, best_score, best_scores = scored_templates[0]
        
        # Prepare alternatives (top 3)
        alternatives = []
        for template, score, scores in scored_templates[1:4]:  # Skip first (best), take next 3
            alternatives.append({
                "template_id": template.template_id,
                "name": template.name,
                "score": round(score, 1),
                "key_strengths": self._identify_key_strengths(scores),
                "considerations": self._identify_considerations(template, criteria)
            })
        
        # Assess customization requirements
        customization_requirements = self._assess_customization_requirements(best_template, criteria)
        
        # Determine confidence level
        confidence_level = self._calculate_selection_confidence(best_score, best_scores, criteria)
        
        # Risk factors
        risk_factors = self._identify_risk_factors(best_template, criteria)
        
        state.add_decision(
            f"Selected template: {best_template.name}",
            f"Score: {best_score:.1f}/100, Confidence: {confidence_level}",
            confidence_level
        )
        
        selection_result = {
            "selected_template": {
                "template_id": best_template.template_id,
                "name": best_template.name,
                "document_type": best_template.document_type.value,
                "jurisdiction": best_template.jurisdiction,
                "complexity_level": best_template.complexity_level.value,
                "source": best_template.source,
                "persona_alignment": best_template.persona_alignment,
                "content": best_template.content,
                "variables": best_template.variables,
                "key_features": best_template.key_features
            },
            "selection_score": round(best_score, 1),
            "confidence_level": confidence_level,
            "score_breakdown": {k: round(v, 1) for k, v in best_scores.items()},
            "alternatives": alternatives,
            "customization_requirements": customization_requirements,
            "risk_factors": risk_factors,
            "selection_rationale": self._generate_selection_rationale(best_template, best_scores, criteria),
            "selection_status": "success"
        }
        
        return selection_result
    
    def _identify_key_strengths(self, scores: Dict[str, float]) -> List[str]:
        """Identify key strengths based on scores"""
        strengths = []
        
        if scores.get("jurisdiction_match", 0) >= 90:
            strengths.append("Perfect jurisdiction match")
        if scores.get("source_quality", 0) >= 85:
            strengths.append("High-quality source")
        if scores.get("complexity_alignment", 0) >= 90:
            strengths.append("Optimal complexity level")
        if scores.get("persona_alignment", 0) >= 90:
            strengths.append("Perfect stance alignment")
        
        return strengths[:3]  # Top 3 strengths
    
    def _identify_considerations(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> List[str]:
        """Identify considerations or limitations"""
        considerations = []
        
        if template.jurisdiction.lower() != criteria.get("jurisdiction", "").lower():
            considerations.append("May need jurisdiction-specific modifications")
        
        if template.complexity_level != criteria.get("complexity_level"):
            considerations.append("Complexity level may not be optimal")
        
        if template.persona_alignment != criteria.get("negotiation_stance", "balanced"):
            considerations.append("Negotiation stance differs from preference")
        
        return considerations
    
    def _assess_customization_requirements(self, template: DocumentTemplate, 
                                         criteria: Dict[str, Any]) -> Dict[str, Any]:
        """Assess what customizations will be needed"""
        requirements = {
            "level": "low",  # low, medium, high
            "areas": [],
            "estimated_effort": "minimal"
        }
        
        customization_points = 0
        
        # Check jurisdiction mismatch
        if template.jurisdiction.lower() != criteria.get("jurisdiction", "").lower():
            requirements["areas"].append("jurisdiction_specific_provisions")
            customization_points += 2
        
        # Check complexity mismatch
        if template.complexity_level != criteria.get("complexity_level"):
            requirements["areas"].append("complexity_adjustments")
            customization_points += 1
        
        # Check persona mismatch
        if template.persona_alignment != criteria.get("negotiation_stance", "balanced"):
            requirements["areas"].append("negotiation_stance_adjustments")
            customization_points += 1
        
        # Assess overall level
        if customization_points <= 1:
            requirements["level"] = "low"
            requirements["estimated_effort"] = "minimal"
        elif customization_points <= 3:
            requirements["level"] = "medium"
            requirements["estimated_effort"] = "moderate"
        else:
            requirements["level"] = "high"
            requirements["estimated_effort"] = "significant"
        
        return requirements
    
    def _calculate_selection_confidence(self, score: float, scores: Dict[str, float], 
                                      criteria: Dict[str, Any]) -> str:
        """Calculate confidence level for the selection"""
        if score >= 85:
            return "high"
        elif score >= 70:
            return "medium"
        else:
            return "low"
    
    def _identify_risk_factors(self, template: DocumentTemplate, criteria: Dict[str, Any]) -> List[str]:
        """Identify potential risk factors with the selected template"""
        risks = []
        
        # Add template-specific risk factors
        risks.extend(template.risk_factors)
        
        # Add context-specific risks
        if template.jurisdiction.lower() != criteria.get("jurisdiction", "").lower():
            risks.append("Cross-jurisdiction legal differences")
        
        # Complexity mismatches
        template_complexity = self._complexity_to_number(template.complexity_level)
        required_complexity = self._complexity_to_number(criteria.get("complexity_level", ComplexityLevel.STANDARD))
        
        if template_complexity < required_complexity:
            risks.append("Template may lack provisions for transaction complexity")
        elif template_complexity > required_complexity:
            risks.append("Template may be overly complex for transaction needs")
        
        return risks[:5]  # Top 5 risks
    
    def _generate_selection_rationale(self, template: DocumentTemplate, 
                                    scores: Dict[str, float], criteria: Dict[str, Any]) -> str:
        """Generate human-readable rationale for the selection"""
        rationale_parts = []
        
        # Start with template name and source
        rationale_parts.append(f"Selected {template.name} from {template.source}")
        
        # Add top scoring criteria
        top_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:2]
        
        for criterion, score in top_scores:
            if score >= 80:
                criterion_readable = criterion.replace("_", " ").title()
                rationale_parts.append(f"Strong {criterion_readable.lower()} ({score:.0f}%)")
        
        # Add complexity and jurisdiction info
        if template.jurisdiction.lower() == criteria.get("jurisdiction", "").lower():
            rationale_parts.append(f"Perfect jurisdiction match ({template.jurisdiction})")
        
        return ". ".join(rationale_parts) + "."
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for template selector"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        drafting_context = input_data.get("drafting_context")
        if not drafting_context:
            return {"valid": False, "error": "drafting_context is required"}
        
        if "document_type" not in drafting_context:
            return {"valid": False, "error": "document_type is required in drafting_context"}
        
        return {"valid": True}
    
    async def calculate_confidence(self, state: AgentState) -> float:
        """Calculate confidence based on selection quality"""
        if state.status.name != "COMPLETED":
            return 0.0
        
        output_data = state.output_data
        
        if output_data.get("selection_status") != "success":
            return 0.2
        
        selection_score = output_data.get("selection_score", 0)
        confidence_level = output_data.get("confidence_level", "low")
        
        # Map confidence level and score to numerical confidence
        confidence_mapping = {"high": 0.9, "medium": 0.7, "low": 0.5}
        base_confidence = confidence_mapping.get(confidence_level, 0.5)
        
        # Adjust based on selection score
        score_adjustment = (selection_score / 100.0) * 0.2  # Up to 0.2 adjustment
        
        return min(1.0, base_confidence + score_adjustment)
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "validate_input", "score_template", "assess_complexity"] 