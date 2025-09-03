"""
Drafting Compliance Agent
Ensures regulatory compliance and performs comprehensive risk management
"""

import logging
import re
from typing import Dict, List, Any, Optional, Set, Tuple
from agents.base_agent import BaseAgent, AgentType, AgentState
from agents.template_store import DocumentType
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)


class DraftingComplianceAgent(BaseAgent):
    """Agent for comprehensive compliance checking and risk management"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        super().__init__(AgentType.COMPLIANCE, "DraftingComplianceAgent")
        self.llm_service = llm_service or LLMService()
        
        # Compliance rules and patterns
        self.compliance_rules = self._initialize_compliance_rules()
        self.risk_patterns = self._initialize_risk_patterns()
        self.jurisdiction_specific_rules = self._initialize_jurisdiction_rules()
        
        # Regulatory frameworks
        self.regulatory_frameworks = {
            "securities": ["SEC regulations", "Blue sky laws", "1933 Act", "1934 Act"],
            "corporate": ["Delaware General Corporation Law", "Model Business Corporation Act"],
            "employment": ["Fair Labor Standards Act", "Equal Employment Opportunity"],
            "privacy": ["CCPA", "GDPR considerations", "Privacy policies"]
        }
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for compliance checking"""
        try:
            state.add_reasoning("Starting comprehensive compliance analysis")
            
            input_data = state.input_data
            
            # Extract compliance inputs
            document_content = input_data.get("document_content", "")
            document_type = input_data.get("document_type")
            jurisdiction = input_data.get("jurisdiction", "Delaware")
            context = input_data.get("context", {})
            
            # Perform comprehensive compliance analysis
            compliance_result = await self._perform_compliance_analysis(
                document_content, document_type, jurisdiction, context, state
            )
            
            state.output_data = compliance_result
            state.add_reasoning("Completed compliance analysis")
            
            return state
            
        except Exception as e:
            state.add_error(f"Compliance analysis failed: {str(e)}")
            return state
    
    async def _perform_compliance_analysis(self, document_content: str, 
                                         document_type: str, jurisdiction: str,
                                         context: Dict[str, Any], 
                                         state: AgentState) -> Dict[str, Any]:
        """Perform comprehensive compliance analysis"""
        
        state.add_reasoning(f"Analyzing compliance for {document_type} in {jurisdiction}")
        
        # Basic compliance checks
        basic_compliance = await self._check_basic_compliance(
            document_content, document_type, state
        )
        
        # Jurisdiction-specific compliance
        jurisdiction_compliance = await self._check_jurisdiction_compliance(
            document_content, jurisdiction, document_type, state
        )
        
        # Risk pattern analysis
        risk_analysis = await self._analyze_risk_patterns(
            document_content, document_type, state
        )
        
        # Regulatory compliance
        regulatory_compliance = await self._check_regulatory_compliance(
            document_content, document_type, context, state
        )
        
        # Language clarity and enforceability
        clarity_analysis = await self._analyze_clarity_enforceability(
            document_content, state
        )
        
        # AI-powered compliance review
        ai_compliance = await self._ai_compliance_review(
            document_content, document_type, jurisdiction, state
        )
        
        # Consolidate findings
        overall_compliance = self._consolidate_compliance_findings(
            basic_compliance, jurisdiction_compliance, risk_analysis,
            regulatory_compliance, clarity_analysis, ai_compliance, state
        )
        
        return overall_compliance
    
    async def _check_basic_compliance(self, document_content: str, 
                                    document_type: str, state: AgentState) -> Dict[str, Any]:
        """Check basic compliance requirements"""
        findings = {
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "missing_elements": []
        }
        
        # Check for required elements based on document type
        required_elements = self._get_required_elements(document_type)
        
        for element in required_elements:
            if self._check_element_present(document_content, element):
                findings["passed_checks"].append(f"Required element present: {element}")
            else:
                findings["missing_elements"].append(element)
                findings["failed_checks"].append(f"Missing required element: {element}")
        
        # Check compliance rules
        for rule_id, rule in self.compliance_rules.items():
            result = self._apply_compliance_rule(document_content, rule)
            
            if result["compliant"]:
                findings["passed_checks"].append(f"Compliance rule satisfied: {rule['name']}")
            else:
                findings["failed_checks"].append(f"Compliance rule violated: {rule['name']}")
                if result.get("warning"):
                    findings["warnings"].append(result["message"])
        
        state.add_reasoning(f"Basic compliance: {len(findings['passed_checks'])} passed, {len(findings['failed_checks'])} failed")
        
        return findings
    
    async def _check_jurisdiction_compliance(self, document_content: str, 
                                           jurisdiction: str, document_type: str,
                                           state: AgentState) -> Dict[str, Any]:
        """Check jurisdiction-specific compliance"""
        findings = {
            "jurisdiction": jurisdiction,
            "applicable_laws": [],
            "compliance_issues": [],
            "recommendations": []
        }
        
        jurisdiction_rules = self.jurisdiction_specific_rules.get(jurisdiction.lower(), {})
        
        if not jurisdiction_rules:
            findings["compliance_issues"].append(f"No specific rules available for {jurisdiction}")
            return findings
        
        # Apply jurisdiction-specific rules
        for rule_category, rules in jurisdiction_rules.items():
            for rule in rules:
                if self._is_rule_applicable(rule, document_type):
                    findings["applicable_laws"].append(rule["law"])
                    
                    compliance_result = self._check_jurisdiction_rule(document_content, rule)
                    
                    if not compliance_result["compliant"]:
                        findings["compliance_issues"].append({
                            "rule": rule["name"],
                            "issue": compliance_result["issue"],
                            "severity": rule.get("severity", "medium")
                        })
                        
                        if compliance_result.get("recommendation"):
                            findings["recommendations"].append(compliance_result["recommendation"])
        
        state.add_reasoning(f"Jurisdiction compliance: {len(findings['applicable_laws'])} laws, {len(findings['compliance_issues'])} issues")
        
        return findings
    
    async def _analyze_risk_patterns(self, document_content: str, 
                                   document_type: str, state: AgentState) -> Dict[str, Any]:
        """Analyze document for risk patterns"""
        findings = {
            "high_risk_patterns": [],
            "medium_risk_patterns": [],
            "low_risk_patterns": [],
            "risk_mitigation_suggestions": []
        }
        
        # Check each risk pattern
        for pattern_id, pattern in self.risk_patterns.items():
            matches = self._find_pattern_matches(document_content, pattern)
            
            if matches:
                risk_finding = {
                    "pattern": pattern["name"],
                    "description": pattern["description"],
                    "matches": matches,
                    "risk_level": pattern["risk_level"],
                    "locations": [match["location"] for match in matches]
                }
                
                if pattern["risk_level"] == "high":
                    findings["high_risk_patterns"].append(risk_finding)
                elif pattern["risk_level"] == "medium":
                    findings["medium_risk_patterns"].append(risk_finding)
                else:
                    findings["low_risk_patterns"].append(risk_finding)
                
                # Add mitigation suggestions
                if pattern.get("mitigation"):
                    findings["risk_mitigation_suggestions"].append({
                        "for_pattern": pattern["name"],
                        "suggestion": pattern["mitigation"]
                    })
        
        # Calculate overall risk score
        risk_score = self._calculate_risk_score(findings)
        findings["overall_risk_score"] = risk_score
        findings["overall_risk_level"] = self._determine_risk_level(risk_score)
        
        state.add_reasoning(f"Risk analysis: {len(findings['high_risk_patterns'])} high, {len(findings['medium_risk_patterns'])} medium risk patterns")
        
        return findings
    
    async def _check_regulatory_compliance(self, document_content: str, 
                                         document_type: str, context: Dict[str, Any],
                                         state: AgentState) -> Dict[str, Any]:
        """Check regulatory compliance based on document type"""
        findings = {
            "applicable_regulations": [],
            "compliance_status": {},
            "violations": [],
            "recommendations": []
        }
        
        # Determine applicable regulations
        applicable_regs = self._get_applicable_regulations(document_type, context)
        findings["applicable_regulations"] = applicable_regs
        
        # Check securities regulations
        if "securities" in applicable_regs:
            securities_compliance = self._check_securities_compliance(document_content, context)
            findings["compliance_status"]["securities"] = securities_compliance
            
            if not securities_compliance["compliant"]:
                findings["violations"].extend(securities_compliance.get("violations", []))
                findings["recommendations"].extend(securities_compliance.get("recommendations", []))
        
        # Check corporate law compliance
        if "corporate" in applicable_regs:
            corporate_compliance = self._check_corporate_compliance(document_content, context)
            findings["compliance_status"]["corporate"] = corporate_compliance
            
            if not corporate_compliance["compliant"]:
                findings["violations"].extend(corporate_compliance.get("violations", []))
                findings["recommendations"].extend(corporate_compliance.get("recommendations", []))
        
        # Check employment law compliance
        if "employment" in applicable_regs:
            employment_compliance = self._check_employment_compliance(document_content, context)
            findings["compliance_status"]["employment"] = employment_compliance
            
            if not employment_compliance["compliant"]:
                findings["violations"].extend(employment_compliance.get("violations", []))
                findings["recommendations"].extend(employment_compliance.get("recommendations", []))
        
        state.add_reasoning(f"Regulatory compliance: {len(applicable_regs)} frameworks, {len(findings['violations'])} violations")
        
        return findings
    
    async def _analyze_clarity_enforceability(self, document_content: str, 
                                            state: AgentState) -> Dict[str, Any]:
        """Analyze document clarity and enforceability"""
        findings = {
            "clarity_issues": [],
            "enforceability_concerns": [],
            "ambiguous_terms": [],
            "suggested_improvements": []
        }
        
        # Check for ambiguous language
        ambiguous_patterns = [
            r'\breasonable\s+efforts?\b',
            r'\bcommercially\s+reasonable\b',
            r'\bpromptly\b',
            r'\btimely\b',
            r'\bappropriate\b',
            r'\bsatisfactory\s+to\b',
            r'\bmaterial\s+adverse\b'
        ]
        
        for pattern in ambiguous_patterns:
            matches = re.finditer(pattern, document_content, re.IGNORECASE)
            for match in matches:
                findings["ambiguous_terms"].append({
                    "term": match.group(),
                    "location": match.span(),
                    "suggestion": "Consider defining this term more specifically"
                })
        
        # Check for enforceability issues
        enforceability_patterns = {
            r'\bunlimited\s+liability\b': "Unlimited liability may be unenforceable",
            r'\bpersonal\s+guarantee\b': "Personal guarantees require specific execution formalities",
            r'\bspecific\s+performance\b': "Specific performance remedies may be difficult to enforce",
            r'\bliquidated\s+damages\b': "Liquidated damages must be reasonable estimate of actual damages"
        }
        
        for pattern, concern in enforceability_patterns.items():
            if re.search(pattern, document_content, re.IGNORECASE):
                findings["enforceability_concerns"].append(concern)
        
        # Analyze sentence structure and complexity
        complexity_analysis = self._analyze_sentence_complexity(document_content)
        if complexity_analysis["avg_sentence_length"] > 30:
            findings["clarity_issues"].append("Average sentence length is very long - consider breaking into shorter sentences")
        
        state.add_reasoning(f"Clarity analysis: {len(findings['ambiguous_terms'])} ambiguous terms, {len(findings['enforceability_concerns'])} enforceability concerns")
        
        return findings
    
    async def _ai_compliance_review(self, document_content: str, document_type: str,
                                  jurisdiction: str, state: AgentState) -> Dict[str, Any]:
        """Use AI for comprehensive compliance review"""
        try:
            review_prompt = f"""
            Please perform a comprehensive legal compliance review of this {document_type} document 
            governed by {jurisdiction} law. Focus on:
            
            1. Legal accuracy and compliance with applicable laws
            2. Potential enforceability issues
            3. Risk factors and liability concerns
            4. Missing standard provisions
            5. Ambiguous or problematic language
            
            Provide specific, actionable feedback.
            """
            
            ai_result = await self.llm_service.analyze_document(document_content, "compliance")
            
            if "error" in ai_result:
                state.add_warning(f"AI compliance review failed: {ai_result['error']}")
                return {"ai_review_available": False, "error": ai_result["error"]}
            
            # Parse AI response
            ai_content = ai_result["content"]
            
            return {
                "ai_review_available": True,
                "ai_analysis": ai_content,
                "model_used": ai_result.get("model", "unknown"),
                "ai_confidence": 0.8  # AI analysis confidence
            }
            
        except Exception as e:
            state.add_warning(f"AI compliance review error: {str(e)}")
            return {"ai_review_available": False, "error": str(e)}
    
    def _consolidate_compliance_findings(self, basic_compliance: Dict[str, Any],
                                       jurisdiction_compliance: Dict[str, Any],
                                       risk_analysis: Dict[str, Any],
                                       regulatory_compliance: Dict[str, Any],
                                       clarity_analysis: Dict[str, Any],
                                       ai_compliance: Dict[str, Any],
                                       state: AgentState) -> Dict[str, Any]:
        """Consolidate all compliance findings into comprehensive report"""
        
        # Calculate overall compliance score
        compliance_score = self._calculate_overall_compliance_score(
            basic_compliance, jurisdiction_compliance, risk_analysis,
            regulatory_compliance, clarity_analysis
        )
        
        # Determine overall compliance level
        if compliance_score >= 90:
            compliance_level = "excellent"
        elif compliance_score >= 80:
            compliance_level = "good"
        elif compliance_score >= 70:
            compliance_level = "acceptable"
        elif compliance_score >= 60:
            compliance_level = "needs_improvement"
        else:
            compliance_level = "poor"
        
        # Consolidate all issues
        all_issues = []
        all_issues.extend(basic_compliance.get("failed_checks", []))
        all_issues.extend([issue["issue"] for issue in jurisdiction_compliance.get("compliance_issues", [])])
        all_issues.extend(regulatory_compliance.get("violations", []))
        all_issues.extend(clarity_analysis.get("clarity_issues", []))
        all_issues.extend(clarity_analysis.get("enforceability_concerns", []))
        
        # Consolidate recommendations
        all_recommendations = []
        all_recommendations.extend(jurisdiction_compliance.get("recommendations", []))
        all_recommendations.extend(regulatory_compliance.get("recommendations", []))
        all_recommendations.extend(clarity_analysis.get("suggested_improvements", []))
        all_recommendations.extend(risk_analysis.get("risk_mitigation_suggestions", []))
        
        # Create action items
        action_items = self._create_action_items(all_issues, all_recommendations)
        
        state.add_decision(
            f"Compliance analysis completed",
            f"Score: {compliance_score}/100, Level: {compliance_level}",
            compliance_score / 100.0
        )
        
        return {
            "compliance_score": compliance_score,
            "compliance_level": compliance_level,
            "overall_status": "passed" if compliance_score >= 70 else "failed",
            
            # Detailed findings
            "basic_compliance": basic_compliance,
            "jurisdiction_compliance": jurisdiction_compliance,
            "risk_analysis": risk_analysis,
            "regulatory_compliance": regulatory_compliance,
            "clarity_analysis": clarity_analysis,
            "ai_compliance": ai_compliance,
            
            # Summary
            "summary": {
                "total_issues": len(all_issues),
                "critical_issues": len([i for i in all_issues if "critical" in str(i).lower()]),
                "total_recommendations": len(all_recommendations),
                "overall_risk_level": risk_analysis.get("overall_risk_level", "medium")
            },
            
            # Actionable items
            "action_items": action_items,
            "next_steps": self._recommend_next_steps(compliance_level, all_issues),
            
            # Metadata
            "analysis_timestamp": state.created_at.isoformat(),
            "analysis_agent": self.agent_name
        }
    
    # Helper methods for compliance rules and patterns
    def _initialize_compliance_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize basic compliance rules"""
        return {
            "governing_law_clause": {
                "name": "Governing Law Clause Required",
                "description": "Document must specify governing law",
                "pattern": r"governed?\s+by.*law",
                "required": True,
                "severity": "high"
            },
            "signature_blocks": {
                "name": "Signature Blocks Present",
                "description": "Document must have signature blocks for all parties",
                "pattern": r"signature|signed?\s+by",
                "required": True,
                "severity": "medium"
            },
            "defined_terms": {
                "name": "Consistent Defined Terms",
                "description": "Capitalized terms should be consistently defined",
                "required": False,
                "severity": "low"
            }
        }
    
    def _initialize_risk_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize risk pattern definitions"""
        return {
            "unlimited_liability": {
                "name": "Unlimited Liability",
                "description": "Provisions that create unlimited liability exposure",
                "pattern": r"unlimited\s+liability|without\s+limitation",
                "risk_level": "high",
                "mitigation": "Add liability caps and limitations"
            },
            "personal_guarantee": {
                "name": "Personal Guarantee",
                "description": "Personal guarantees create individual liability",
                "pattern": r"personal(?:ly)?\s+guarantee",
                "risk_level": "high",
                "mitigation": "Ensure proper execution and consider limitations"
            },
            "broad_indemnification": {
                "name": "Broad Indemnification",
                "description": "Very broad indemnification provisions",
                "pattern": r"indemnify.*all.*losses|indemnify.*any.*claim",
                "risk_level": "medium",
                "mitigation": "Add carve-outs and limitations"
            },
            "liquidated_damages": {
                "name": "Liquidated Damages",
                "description": "Liquidated damages provisions may be unenforceable if unreasonable",
                "pattern": r"liquidated\s+damages",
                "risk_level": "medium",
                "mitigation": "Ensure damages are reasonable estimate of actual harm"
            }
        }
    
    def _initialize_jurisdiction_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize jurisdiction-specific rules"""
        return {
            "delaware": {
                "corporate": [
                    {
                        "name": "Delaware Corporate Formalities",
                        "law": "Delaware General Corporation Law",
                        "pattern": r"board\s+resolution|stockholder\s+consent",
                        "severity": "high",
                        "applicable_documents": ["spa", "merger"]
                    }
                ],
                "securities": [
                    {
                        "name": "Delaware Blue Sky Exemption",
                        "law": "Delaware Securities Law",
                        "pattern": r"rule\s+506|regulation\s+d",
                        "severity": "medium",
                        "applicable_documents": ["safe", "stock_purchase"]
                    }
                ]
            },
            "california": {
                "employment": [
                    {
                        "name": "California At-Will Employment",
                        "law": "California Labor Code",
                        "pattern": r"at.?will\s+employment",
                        "severity": "high",
                        "applicable_documents": ["employment"]
                    },
                    {
                        "name": "California Non-Compete Restrictions",
                        "law": "California Business and Professions Code Section 16600",
                        "pattern": r"non.?compete|restraint.*trade",
                        "severity": "critical",
                        "applicable_documents": ["employment", "nda"]
                    }
                ]
            }
        }
    
    # Implementation of helper methods
    def _get_required_elements(self, document_type: str) -> List[str]:
        """Get required elements for document type"""
        requirements = {
            "share_purchase_agreement": ["parties", "purchase_price", "shares", "governing_law"],
            "safe": ["investment_amount", "valuation_cap", "conversion_terms"],
            "nda": ["confidential_information", "obligations", "term"],
            "employment": ["position", "compensation", "termination"],
            "term_sheet": ["investment_terms", "valuation", "governance"]
        }
        
        return requirements.get(document_type, ["parties", "governing_law"])
    
    def _check_element_present(self, content: str, element: str) -> bool:
        """Check if required element is present in content"""
        element_patterns = {
            "parties": r"party|parties|buyer|seller|company|investor|employee|employer",
            "purchase_price": r"purchase\s+price|consideration|\$[\d,]+",
            "shares": r"shares?|stock|equity",
            "governing_law": r"govern(ed)?\s+by|governing\s+law",
            "investment_amount": r"investment\s+amount|\$[\d,]+.*invest",
            "valuation_cap": r"valuation\s+cap|\$[\d,]+.*valuation",
            "conversion_terms": r"conversion|convert",
            "confidential_information": r"confidential|proprietary",
            "obligations": r"obligation|duty|shall.*not",
            "term": r"term|duration|period",
            "position": r"position|title|role",
            "compensation": r"salary|compensation|pay",
            "termination": r"terminat|end.*employment"
        }
        
        pattern = element_patterns.get(element, element)
        return bool(re.search(pattern, content, re.IGNORECASE))
    
    def _apply_compliance_rule(self, content: str, rule: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a compliance rule to content"""
        if "pattern" in rule:
            match = re.search(rule["pattern"], content, re.IGNORECASE)
            compliant = bool(match) if rule.get("required", True) else True
        else:
            # Custom rule logic would go here
            compliant = True
        
        return {
            "compliant": compliant,
            "message": rule.get("description", ""),
            "warning": rule.get("severity") == "low"
        }
    
    def _find_pattern_matches(self, content: str, pattern: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find pattern matches in content"""
        matches = []
        if "pattern" in pattern:
            for match in re.finditer(pattern["pattern"], content, re.IGNORECASE):
                matches.append({
                    "text": match.group(),
                    "location": match.span(),
                    "context": content[max(0, match.start()-50):match.end()+50]
                })
        return matches
    
    def _calculate_risk_score(self, findings: Dict[str, Any]) -> float:
        """Calculate overall risk score"""
        high_risk_count = len(findings.get("high_risk_patterns", []))
        medium_risk_count = len(findings.get("medium_risk_patterns", []))
        low_risk_count = len(findings.get("low_risk_patterns", []))
        
        # Weighted risk score (lower is better)
        risk_score = (high_risk_count * 10) + (medium_risk_count * 5) + (low_risk_count * 1)
        
        # Convert to 0-100 scale (higher is riskier)
        normalized_score = min(100, risk_score * 2)
        
        return normalized_score
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """Determine risk level from score"""
        if risk_score >= 80:
            return "high"
        elif risk_score >= 40:
            return "medium"
        else:
            return "low"
    
    def _get_applicable_regulations(self, document_type: str, context: Dict[str, Any]) -> List[str]:
        """Determine applicable regulations for document type"""
        regulations = []
        
        # Securities regulations
        if document_type in ["safe", "stock_purchase", "term_sheet"]:
            regulations.append("securities")
        
        # Corporate law
        if document_type in ["share_purchase_agreement", "merger", "stock_purchase"]:
            regulations.append("corporate")
        
        # Employment law
        if document_type in ["employment"]:
            regulations.append("employment")
        
        return regulations
    
    def _check_securities_compliance(self, content: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check securities law compliance"""
        violations = []
        recommendations = []
        
        # Check for securities disclosures
        if not re.search(r"securities.*not.*registered", content, re.IGNORECASE):
            violations.append("Missing securities registration disclosure")
            recommendations.append("Add disclosure that securities are not registered")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "recommendations": recommendations
        }
    
    def _check_corporate_compliance(self, content: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check corporate law compliance"""
        violations = []
        recommendations = []
        
        # Check for corporate resolutions
        if not re.search(r"board.*resolution|director.*approval", content, re.IGNORECASE):
            violations.append("No mention of board approval/resolution")
            recommendations.append("Include reference to required board resolutions")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "recommendations": recommendations
        }
    
    def _check_employment_compliance(self, content: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check employment law compliance"""
        violations = []
        recommendations = []
        
        # Check for at-will employment clause
        if not re.search(r"at.?will.*employment", content, re.IGNORECASE):
            violations.append("Missing at-will employment clause")
            recommendations.append("Include at-will employment provision")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "recommendations": recommendations
        }
    
    def _analyze_sentence_complexity(self, content: str) -> Dict[str, Any]:
        """Analyze sentence complexity"""
        sentences = re.split(r'[.!?]+', content)
        sentence_lengths = [len(sentence.split()) for sentence in sentences if sentence.strip()]
        
        if sentence_lengths:
            avg_length = sum(sentence_lengths) / len(sentence_lengths)
            max_length = max(sentence_lengths)
        else:
            avg_length = 0
            max_length = 0
        
        return {
            "avg_sentence_length": avg_length,
            "max_sentence_length": max_length,
            "total_sentences": len(sentence_lengths)
        }
    
    def _calculate_overall_compliance_score(self, basic_compliance: Dict[str, Any],
                                          jurisdiction_compliance: Dict[str, Any],
                                          risk_analysis: Dict[str, Any],
                                          regulatory_compliance: Dict[str, Any],
                                          clarity_analysis: Dict[str, Any]) -> float:
        """Calculate overall compliance score"""
        
        # Basic compliance score
        basic_passed = len(basic_compliance.get("passed_checks", []))
        basic_failed = len(basic_compliance.get("failed_checks", []))
        basic_score = (basic_passed / max(1, basic_passed + basic_failed)) * 100
        
        # Jurisdiction compliance score
        jurisdiction_issues = len(jurisdiction_compliance.get("compliance_issues", []))
        jurisdiction_score = max(0, 100 - (jurisdiction_issues * 20))
        
        # Risk score (invert since lower risk is better)
        risk_score = max(0, 100 - risk_analysis.get("overall_risk_score", 50))
        
        # Regulatory compliance score
        regulatory_violations = len(regulatory_compliance.get("violations", []))
        regulatory_score = max(0, 100 - (regulatory_violations * 25))
        
        # Clarity score
        clarity_issues = len(clarity_analysis.get("clarity_issues", []))
        enforceability_issues = len(clarity_analysis.get("enforceability_concerns", []))
        clarity_score = max(0, 100 - ((clarity_issues + enforceability_issues) * 10))
        
        # Weighted average
        weighted_score = (
            basic_score * 0.3 +
            jurisdiction_score * 0.2 +
            risk_score * 0.2 +
            regulatory_score * 0.2 +
            clarity_score * 0.1
        )
        
        return round(weighted_score, 1)
    
    def _create_action_items(self, issues: List[str], recommendations: List[str]) -> List[Dict[str, Any]]:
        """Create actionable items from issues and recommendations"""
        action_items = []
        
        # Convert issues to action items
        for i, issue in enumerate(issues[:10]):  # Limit to top 10
            action_items.append({
                "id": f"issue_{i+1}",
                "type": "issue",
                "description": issue,
                "priority": "high" if "critical" in issue.lower() else "medium",
                "action": f"Resolve: {issue}"
            })
        
        # Convert recommendations to action items
        for i, recommendation in enumerate(recommendations[:5]):  # Limit to top 5
            action_items.append({
                "id": f"recommendation_{i+1}",
                "type": "recommendation",
                "description": recommendation,
                "priority": "medium",
                "action": f"Implement: {recommendation}"
            })
        
        return action_items
    
    def _recommend_next_steps(self, compliance_level: str, issues: List[str]) -> List[str]:
        """Recommend next steps based on compliance level"""
        if compliance_level == "poor":
            return [
                "Comprehensive document revision required",
                "Legal review strongly recommended",
                "Address all critical compliance issues",
                "Consider using different template or approach"
            ]
        elif compliance_level in ["needs_improvement", "acceptable"]:
            return [
                "Address identified compliance issues",
                "Review jurisdiction-specific requirements",
                "Consider legal consultation for complex provisions",
                "Implement risk mitigation suggestions"
            ]
        else:
            return [
                "Final review of minor issues",
                "Verify all variable substitutions",
                "Standard legal review recommended",
                "Document ready for execution preparation"
            ]
    
    def _is_rule_applicable(self, rule: Dict[str, Any], document_type: str) -> bool:
        """Check if a jurisdiction rule applies to document type"""
        applicable_docs = rule.get("applicable_documents", [])
        return not applicable_docs or document_type in applicable_docs
    
    def _check_jurisdiction_rule(self, content: str, rule: Dict[str, Any]) -> Dict[str, Any]:
        """Check a specific jurisdiction rule"""
        if "pattern" in rule:
            match = re.search(rule["pattern"], content, re.IGNORECASE)
            compliant = bool(match)
        else:
            compliant = True  # Default to compliant if no pattern
        
        return {
            "compliant": compliant,
            "issue": f"Rule violation: {rule['name']}" if not compliant else None,
            "recommendation": f"Ensure compliance with {rule['law']}" if not compliant else None
        }
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for compliance agent"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        if not input_data.get("document_content"):
            return {"valid": False, "error": "document_content is required"}
        
        return {"valid": True}
    
    async def calculate_confidence(self, state: AgentState) -> float:
        """Calculate confidence based on analysis completeness"""
        if state.status.name != "COMPLETED":
            return 0.0
        
        output_data = state.output_data
        compliance_score = output_data.get("compliance_score", 0)
        
        # High confidence if analysis completed successfully
        if compliance_score >= 80 and not state.errors:
            return 0.9
        elif compliance_score >= 60:
            return 0.8
        else:
            return 0.7
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "validate_input", "check_compliance", "analyze_risks", "review_clarity"] 