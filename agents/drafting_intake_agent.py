"""
Drafting Intake Agent
Gathers structured deal information and legal context through dynamic Q&A
"""

import logging
from typing import Dict, List, Any, Optional
from agents.base_agent import BaseAgent, AgentType, AgentState
from agents.template_store import DocumentType
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)


class DraftingIntakeAgent(BaseAgent):
    """Agent for gathering structured deal information through intelligent Q&A"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        super().__init__(AgentType.INTAKE, "DraftingIntakeAgent")
        self.llm_service = llm_service or LLMService()
        
        # Question flows for different document types
        self.question_flows = {
            DocumentType.SPA: self._get_spa_questions(),
            DocumentType.SAFE: self._get_safe_questions(),
            DocumentType.TERM_SHEET: self._get_term_sheet_questions(),
            DocumentType.NDA: self._get_nda_questions(),
            DocumentType.EMPLOYMENT: self._get_employment_questions()
        }
        
        # Required fields for each document type
        self.required_fields = {
            DocumentType.SPA: ["purchaser_name", "seller_name", "purchase_price", "shares_quantity", "jurisdiction"],
            DocumentType.SAFE: ["company_name", "investor_name", "investment_amount", "valuation_cap"],
            DocumentType.TERM_SHEET: ["company_name", "investor_name", "investment_amount", "valuation"],
            DocumentType.NDA: ["party_a", "party_b", "duration", "jurisdiction"],
            DocumentType.EMPLOYMENT: ["employer_name", "employee_name", "position", "salary", "jurisdiction"]
        }
    
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic for intake process"""
        try:
            state.add_reasoning("Starting structured data collection process")
            
            input_data = state.input_data
            mode = input_data.get("mode", "interactive")  # interactive or batch
            
            if mode == "batch":
                # Process batch answers
                result = await self._process_batch_answers(state)
            else:
                # Interactive Q&A mode
                result = await self._process_interactive_qa(state)
            
            state.output_data = result
            state.add_reasoning("Completed intake data collection")
            
            return state
            
        except Exception as e:
            state.add_error(f"Intake processing failed: {str(e)}")
            return state
    
    async def _process_batch_answers(self, state: AgentState) -> Dict[str, Any]:
        """Process pre-provided answers in batch mode"""
        input_data = state.input_data
        answers = input_data.get("answers", {})
        
        state.add_reasoning("Processing batch mode answers")
        
        # Determine document type
        document_type_str = answers.get("document_type")
        if not document_type_str:
            state.add_error("Document type is required")
            return {"error": "Document type is required"}
        
        try:
            document_type = self._parse_document_type(document_type_str)
        except ValueError as e:
            state.add_error(f"Invalid document type: {document_type_str}")
            return {"error": f"Invalid document type: {document_type_str}"}
        
        # Validate and structure answers
        structured_data = await self._validate_and_structure_answers(document_type, answers, state)
        
        # Calculate completeness
        completeness_score = self._calculate_completeness(document_type, structured_data)
        
        state.add_decision(
            f"Processed batch answers for {document_type.value}",
            f"Completeness: {completeness_score:.1%}",
            completeness_score
        )
        
        return {
            "document_type": document_type.value,
            "structured_data": structured_data,
            "completeness_score": completeness_score,
            "mode": "batch",
            "requires_additional_input": completeness_score < 0.8,
            "missing_fields": self._get_missing_fields(document_type, structured_data)
        }
    
    async def _process_interactive_qa(self, state: AgentState) -> Dict[str, Any]:
        """Process interactive Q&A mode"""
        input_data = state.input_data
        answered_questions = input_data.get("answered_questions", {})
        
        state.add_reasoning("Processing interactive Q&A mode")
        
        # Determine document type from answered questions or ask for it
        document_type_str = answered_questions.get("document_type")
        if not document_type_str:
            return {
                "requires_human_input": True,
                "human_feedback": {
                    "next_questions": [self._get_document_type_question()],
                    "context": "Document type selection",
                    "step": "document_type_selection"
                }
            }
        
        try:
            document_type = self._parse_document_type(document_type_str)
        except ValueError:
            return {
                "error": f"Invalid document type: {document_type_str}",
                "requires_human_input": True,
                "human_feedback": {
                    "next_questions": [self._get_document_type_question()],
                    "context": "Document type re-selection",
                    "step": "document_type_selection"
                }
            }
        
        # Get question flow for this document type
        questions = self.question_flows[document_type]
        
        # Determine next questions to ask
        next_questions = self._get_next_questions(questions, answered_questions)
        
        if next_questions:
            # More questions needed
            completeness_score = self._calculate_completeness(document_type, answered_questions)
            
            return {
                "document_type": document_type.value,
                "requires_human_input": True,
                "human_feedback": {
                    "next_questions": next_questions,
                    "context": f"Gathering information for {document_type.value}",
                    "step": "data_collection",
                    "progress": f"{len(answered_questions)}/{len(questions)} questions answered",
                    "completeness_score": completeness_score
                },
                "structured_data": answered_questions
            }
        else:
            # All questions answered, structure the data
            structured_data = await self._validate_and_structure_answers(document_type, answered_questions, state)
            completeness_score = self._calculate_completeness(document_type, structured_data)
            
            state.add_decision(
                f"Completed interactive Q&A for {document_type.value}",
                f"Completeness: {completeness_score:.1%}",
                completeness_score
            )
            
            return {
                "document_type": document_type.value,
                "structured_data": structured_data,
                "completeness_score": completeness_score,
                "mode": "interactive",
                "requires_additional_input": False
            }
    
    def _parse_document_type(self, document_type_str: str) -> DocumentType:
        """Parse document type string to enum"""
        document_type_str = document_type_str.lower().strip()
        
        mapping = {
            "spa": DocumentType.SPA,
            "share purchase agreement": DocumentType.SPA,
            "Sales Purchase Agreement": DocumentType.SPA,
            "safe": DocumentType.SAFE,
            "simple agreement for future equity": DocumentType.SAFE,
            "term sheet": DocumentType.TERM_SHEET,
            "termsheet": DocumentType.TERM_SHEET,
            "nda": DocumentType.NDA,
            "non-disclosure agreement": DocumentType.NDA,
            "confidentiality agreement": DocumentType.NDA,
            "employment": DocumentType.EMPLOYMENT,
            "employment agreement": DocumentType.EMPLOYMENT,
            "employment contract": DocumentType.EMPLOYMENT
        }
        
        document_type = mapping.get(document_type_str)
        if not document_type:
            raise ValueError(f"Unknown document type: {document_type_str}")
        
        return document_type
    
    def _get_document_type_question(self) -> Dict[str, Any]:
        """Get document type selection question"""
        return {
            "id": "document_type",
            "question": "What type of legal document would you like to draft?",
            "type": "select",
            "options": [
                {"value": "SPA", "label": "Share Purchase Agreement (SPA)"},
                {"value": "SAFE", "label": "Simple Agreement for Future Equity (SAFE)"},
                {"value": "Term Sheet", "label": "Term Sheet"},
                {"value": "NDA", "label": "Non-Disclosure Agreement (NDA)"},
                {"value": "Employment", "label": "Employment Agreement"}
            ],
            "required": True,
            "help_text": "Select the type of document you need to draft"
        }
    
    def _get_spa_questions(self) -> List[Dict[str, Any]]:
        """Get questions for SPA documents"""
        return [
            {
                "id": "transaction_context",
                "question": "What is the context of this transaction?",
                "type": "text",
                "help_text": "Brief description of the business reason for the share purchase"
            },
            {
                "id": "purchaser_name",
                "question": "Who is the purchaser?",
                "type": "text",
                "required": True,
                "help_text": "Full legal name of the purchasing entity or individual"
            },
            {
                "id": "seller_name",
                "question": "Who is the seller?",
                "type": "text",
                "required": True,
                "help_text": "Full legal name of the selling entity or individual"
            },
            {
                "id": "company_name",
                "question": "What is the name of the company whose shares are being purchased?",
                "type": "text",
                "required": True
            },
            {
                "id": "shares_quantity",
                "question": "How many shares are being purchased?",
                "type": "number",
                "required": True,
                "help_text": "Number of shares to be transferred"
            },
            {
                "id": "share_class",
                "question": "What class of shares?",
                "type": "select",
                "options": [
                    {"value": "Common Stock", "label": "Common Stock"},
                    {"value": "Preferred Stock", "label": "Preferred Stock"},
                    {"value": "Series A", "label": "Series A Preferred"},
                    {"value": "Series B", "label": "Series B Preferred"}
                ],
                "default": "Common Stock"
            },
            {
                "id": "purchase_price",
                "question": "What is the total purchase price?",
                "type": "currency",
                "required": True,
                "help_text": "Total amount to be paid for the shares"
            },
            {
                "id": "payment_structure",
                "question": "How will payment be made?",
                "type": "select",
                "options": [
                    {"value": "Cash at closing", "label": "Cash at closing"},
                    {"value": "Installments", "label": "Installment payments"},
                    {"value": "Escrow", "label": "Escrow arrangement"},
                    {"value": "Mixed", "label": "Mixed structure"}
                ],
                "default": "Cash at closing"
            },
            {
                "id": "jurisdiction",
                "question": "Which jurisdiction will govern this agreement?",
                "type": "select",
                "options": [
                    {"value": "Delaware", "label": "Delaware"},
                    {"value": "California", "label": "California"},
                    {"value": "New York", "label": "New York"},
                    {"value": "Texas", "label": "Texas"}
                ],
                "required": True,
                "default": "Delaware"
            },
            {
                "id": "closing_date",
                "question": "When should the closing occur?",
                "type": "date",
                "help_text": "Target date for completing the transaction"
            },
            {
                "id": "negotiation_stance",
                "question": "What is your preferred negotiation stance?",
                "type": "select",
                "options": [
                    {"value": "buyer_protective", "label": "Buyer protective"},
                    {"value": "balanced", "label": "Balanced"},
                    {"value": "seller_friendly", "label": "Seller friendly"}
                ],
                "default": "balanced",
                "help_text": "Determines the tone and protective provisions in the agreement"
            }
        ]
    
    def _get_safe_questions(self) -> List[Dict[str, Any]]:
        """Get questions for SAFE documents"""
        return [
            {
                "id": "company_name",
                "question": "What is the name of the company?",
                "type": "text",
                "required": True
            },
            {
                "id": "investor_name",
                "question": "Who is the investor?",
                "type": "text",
                "required": True,
                "help_text": "Full legal name of the investing entity or individual"
            },
            {
                "id": "investment_amount",
                "question": "What is the investment amount?",
                "type": "currency",
                "required": True,
                "help_text": "Amount of money being invested"
            },
            {
                "id": "valuation_cap",
                "question": "What is the valuation cap?",
                "type": "currency",
                "required": True,
                "help_text": "Maximum company valuation for conversion calculation"
            },
            {
                "id": "discount_rate",
                "question": "What discount rate should apply?",
                "type": "percentage",
                "help_text": "Discount percentage on future equity round (typically 15-25%)",
                "default": "20%"
            },
            {
                "id": "safe_type",
                "question": "What type of SAFE?",
                "type": "select",
                "options": [
                    {"value": "cap_only", "label": "Valuation cap only"},
                    {"value": "discount_only", "label": "Discount only"},
                    {"value": "cap_and_discount", "label": "Valuation cap and discount"},
                    {"value": "mfn", "label": "Most favored nation"}
                ],
                "default": "cap_and_discount"
            },
            {
                "id": "pro_rata_rights",
                "question": "Should the investor have pro rata rights?",
                "type": "boolean",
                "default": False,
                "help_text": "Right to participate in future funding rounds"
            }
        ]
    
    def _get_term_sheet_questions(self) -> List[Dict[str, Any]]:
        """Get questions for Term Sheet documents"""
        return [
            {
                "id": "company_name",
                "question": "What is the name of the company?",
                "type": "text",
                "required": True
            },
            {
                "id": "investor_name",
                "question": "Who is the lead investor?",
                "type": "text",
                "required": True
            },
            {
                "id": "funding_round",
                "question": "What funding round is this?",
                "type": "select",
                "options": [
                    {"value": "Seed", "label": "Seed"},
                    {"value": "Series A", "label": "Series A"},
                    {"value": "Series B", "label": "Series B"},
                    {"value": "Series C", "label": "Series C"},
                    {"value": "Bridge", "label": "Bridge Round"}
                ],
                "required": True
            },
            {
                "id": "investment_amount",
                "question": "What is the total investment amount?",
                "type": "currency",
                "required": True
            },
            {
                "id": "pre_money_valuation",
                "question": "What is the pre-money valuation?",
                "type": "currency",
                "required": True
            },
            {
                "id": "liquidation_preference",
                "question": "What liquidation preference?",
                "type": "select",
                "options": [
                    {"value": "1x non-participating", "label": "1x non-participating"},
                    {"value": "1x participating", "label": "1x participating"},
                    {"value": "2x non-participating", "label": "2x non-participating"},
                    {"value": "1x participating capped", "label": "1x participating with cap"}
                ],
                "default": "1x non-participating"
            }
        ]
    
    def _get_nda_questions(self) -> List[Dict[str, Any]]:
        """Get questions for NDA documents"""
        return [
            {
                "id": "party_a",
                "question": "Who is the first party?",
                "type": "text",
                "required": True
            },
            {
                "id": "party_b",
                "question": "Who is the second party?",
                "type": "text",
                "required": True
            },
            {
                "id": "nda_type",
                "question": "What type of NDA?",
                "type": "select",
                "options": [
                    {"value": "mutual", "label": "Mutual (both parties disclose)"},
                    {"value": "one_way", "label": "One-way (only one party discloses)"}
                ],
                "default": "mutual"
            },
            {
                "id": "purpose",
                "question": "What is the purpose of the disclosure?",
                "type": "text",
                "help_text": "e.g., 'evaluation of potential business relationship'"
            },
            {
                "id": "duration",
                "question": "How long should the confidentiality obligation last?",
                "type": "select",
                "options": [
                    {"value": "2 years", "label": "2 years"},
                    {"value": "3 years", "label": "3 years"},
                    {"value": "5 years", "label": "5 years"},
                    {"value": "indefinite", "label": "Indefinite"}
                ],
                "default": "3 years",
                "required": True
            },
            {
                "id": "jurisdiction",
                "question": "Which jurisdiction should govern?",
                "type": "select",
                "options": [
                    {"value": "California", "label": "California"},
                    {"value": "Delaware", "label": "Delaware"},
                    {"value": "New York", "label": "New York"}
                ],
                "required": True,
                "default": "California"
            }
        ]
    
    def _get_employment_questions(self) -> List[Dict[str, Any]]:
        """Get questions for Employment Agreement documents"""
        return [
            {
                "id": "employer_name",
                "question": "What is the name of the employer/company?",
                "type": "text",
                "required": True
            },
            {
                "id": "employee_name",
                "question": "Who is the employee?",
                "type": "text",
                "required": True
            },
            {
                "id": "position",
                "question": "What is the job title/position?",
                "type": "text",
                "required": True
            },
            {
                "id": "salary",
                "question": "What is the annual salary?",
                "type": "currency",
                "required": True
            },
            {
                "id": "start_date",
                "question": "When does employment start?",
                "type": "date"
            },
            {
                "id": "employment_type",
                "question": "What type of employment?",
                "type": "select",
                "options": [
                    {"value": "at_will", "label": "At-will employment"},
                    {"value": "fixed_term", "label": "Fixed term contract"},
                    {"value": "project_based", "label": "Project-based"}
                ],
                "default": "at_will"
            },
            {
                "id": "jurisdiction",
                "question": "Which state governs the employment?",
                "type": "select",
                "options": [
                    {"value": "California", "label": "California"},
                    {"value": "Delaware", "label": "Delaware"},
                    {"value": "New York", "label": "New York"},
                    {"value": "Texas", "label": "Texas"}
                ],
                "required": True
            }
        ]
    
    def _get_next_questions(self, questions: List[Dict[str, Any]], answered: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Determine next questions to ask based on answered questions"""
        next_questions = []
        
        for question in questions:
            if question["id"] not in answered:
                next_questions.append(question)
                # Return up to 3 questions at a time to avoid overwhelming user
                if len(next_questions) >= 3:
                    break
        
        return next_questions
    
    async def _validate_and_structure_answers(self, document_type: DocumentType, 
                                            answers: Dict[str, Any], state: AgentState) -> Dict[str, Any]:
        """Validate and structure the collected answers"""
        structured = {}
        required_fields = self.required_fields.get(document_type, [])
        
        # Copy all answers
        structured.update(answers)
        
        # Validate required fields
        missing_required = []
        for field in required_fields:
            if field not in answers or not answers[field]:
                missing_required.append(field)
        
        if missing_required:
            state.add_warning(f"Missing required fields: {missing_required}")
        
        # Add derived fields
        structured["document_type"] = document_type.value
        structured["collection_timestamp"] = state.created_at.isoformat()
        
        # Standardize currency fields
        currency_fields = ["purchase_price", "investment_amount", "valuation_cap", "pre_money_valuation", "salary"]
        for field in currency_fields:
            if field in structured and structured[field]:
                structured[field] = self._standardize_currency(structured[field])
        
        # Standardize percentage fields
        percentage_fields = ["discount_rate"]
        for field in percentage_fields:
            if field in structured and structured[field]:
                structured[field] = self._standardize_percentage(structured[field])
        
        return structured
    
    def _standardize_currency(self, value: Any) -> str:
        """Standardize currency values"""
        if isinstance(value, (int, float)):
            return f"${value:,.2f}"
        
        if isinstance(value, str):
            # Remove any existing formatting and re-format
            import re
            numeric = re.sub(r'[^\d.]', '', value)
            try:
                amount = float(numeric)
                return f"${amount:,.2f}"
            except ValueError:
                return value
        
        return str(value)
    
    def _standardize_percentage(self, value: Any) -> str:
        """Standardize percentage values"""
        if isinstance(value, (int, float)):
            return f"{value}%"
        
        if isinstance(value, str):
            if "%" not in value:
                return f"{value}%"
            return value
        
        return str(value)
    
    def _calculate_completeness(self, document_type: DocumentType, data: Dict[str, Any]) -> float:
        """Calculate completeness score for the collected data"""
        required_fields = self.required_fields.get(document_type, [])
        total_questions = len(self.question_flows.get(document_type, []))
        
        if not required_fields and not total_questions:
            return 1.0
        
        # Weight required fields more heavily
        required_score = 0.0
        if required_fields:
            completed_required = sum(1 for field in required_fields if field in data and data[field])
            required_score = completed_required / len(required_fields)
        
        # Overall completion score
        if total_questions > 0:
            completed_total = sum(1 for q in self.question_flows[document_type] 
                                if q["id"] in data and data[q["id"]])
            total_score = completed_total / total_questions
        else:
            total_score = 1.0
        
        # Weighted combination (required fields count for 70%)
        return (required_score * 0.7) + (total_score * 0.3)
    
    def _get_missing_fields(self, document_type: DocumentType, data: Dict[str, Any]) -> List[str]:
        """Get list of missing required fields"""
        required_fields = self.required_fields.get(document_type, [])
        return [field for field in required_fields if field not in data or not data[field]]
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input for intake agent"""
        input_data = state.input_data
        
        if not input_data:
            return {"valid": False, "error": "No input data provided"}
        
        mode = input_data.get("mode", "interactive")
        if mode not in ["interactive", "batch"]:
            return {"valid": False, "error": "Mode must be 'interactive' or 'batch'"}
        
        if mode == "batch":
            answers = input_data.get("answers", {})
            if not answers:
                return {"valid": False, "error": "Batch mode requires 'answers' field"}
        
        return {"valid": True}
    
    async def calculate_confidence(self, state: AgentState) -> float:
        """Calculate confidence based on data completeness and quality"""
        if state.status.name != "COMPLETED":
            return 0.0
        
        output_data = state.output_data
        completeness_score = output_data.get("completeness_score", 0.0)
        
        # High confidence if completeness is good and no errors
        if completeness_score >= 0.9 and not state.errors:
            return 0.9
        elif completeness_score >= 0.7 and not state.errors:
            return 0.8
        elif completeness_score >= 0.5:
            return 0.6
        else:
            return 0.4
    
    def get_supported_operations(self) -> List[str]:
        """Return supported operations"""
        return ["execute", "validate_input", "get_questions", "calculate_completeness"] 