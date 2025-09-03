"""
OpenAI Service for Legal Drafting Agents
Uses efficient models (GPT-4, GPT-3.5) instead of expensive Deep Research API
"""

import os
import logging
from typing import Dict, Any, List, Optional, AsyncGenerator
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class OpenAIService:
    """Efficient OpenAI service for legal drafting agents"""
    
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=60.0,
            max_retries=2
        )
        
        # Model configuration for different agent types
        self.model_config = {
            "intake": {
                "model": "gpt-4.1-mini",
                "temperature": 0.3,
                "max_tokens": 1000
            },
            "template_selector": {
                "model": "gpt-4",
                "temperature": 0.2,
                "max_tokens": 1500
            },
            "planning": {
                "model": "gpt-4",
                "temperature": 0.3,
                "max_tokens": 2000
            },
            "clause_crafter": {
                "model": "gpt-4",
                "temperature": 0.4,
                "max_tokens": 3000
            },
            "compliance": {
                "model": "gpt-4",
                "temperature": 0.2,
                "max_tokens": 2000
            },
            "default": {
                "model": "gpt-4.1-mini",
                "temperature": 0.3,
                "max_tokens": 1500
            }
        }
        
        self.logger = logging.getLogger(f"{__name__}.OpenAIService")
    
    async def generate_response(self, agent_type: str, system_prompt: str, 
                              user_prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate response using appropriate model for agent type"""
        try:
            config = self.model_config.get(agent_type, self.model_config["default"])
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            # Add context if provided
            if context:
                context_str = f"Context: {context}"
                messages.append({"role": "user", "content": context_str})
            
            response = await self.client.chat.completions.create(
                model=config["model"],
                messages=messages,
                temperature=config["temperature"],
                max_tokens=config["max_tokens"]
            )
            
            return {
                "content": response.choices[0].message.content,
                "model": config["model"],
                "usage": response.usage.dict() if response.usage else None,
                "finish_reason": response.choices[0].finish_reason
            }
            
        except Exception as e:
            self.logger.error(f"OpenAI generation failed: {str(e)}")
            return {"error": str(e)}
    
    async def generate_legal_content(self, agent_type: str, content_type: str, 
                                   parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate legal content (clauses, sections, etc.)"""
        try:
            system_prompt = self._get_legal_system_prompt(agent_type, content_type)
            user_prompt = self._build_legal_user_prompt(content_type, parameters)
            
            return await self.generate_response(agent_type, system_prompt, user_prompt, parameters)
            
        except Exception as e:
            self.logger.error(f"Legal content generation failed: {str(e)}")
            return {"error": str(e)}
    
    async def analyze_document(self, document_text: str, analysis_type: str) -> Dict[str, Any]:
        """Analyze document for various purposes"""
        try:
            system_prompt = self._get_analysis_system_prompt(analysis_type)
            user_prompt = f"Please analyze the following document:\n\n{document_text}"
            
            return await self.generate_response("compliance", system_prompt, user_prompt)
            
        except Exception as e:
            self.logger.error(f"Document analysis failed: {str(e)}")
            return {"error": str(e)}
    
    async def extract_document_information(self, document_text: str, 
                                         document_type: str) -> Dict[str, Any]:
        """Extract structured information from a document"""
        try:
            system_prompt = f"""You are a legal document analysis expert. Extract key information from {document_type} documents.
            
            Return the information in a structured JSON format with the following fields:
            - parties: List of parties involved
            - key_terms: Important terms and conditions
            - financial_terms: Monetary amounts, valuations, etc.
            - dates: Important dates and deadlines
            - jurisdiction: Governing law or jurisdiction
            - document_type: Type of document
            - summary: Brief summary of the document
            
            Focus on accuracy and completeness. If information is not available, mark as null."""
            
            user_prompt = f"Extract information from this {document_type}:\n\n{document_text}"
            
            return await self.generate_response("intake", system_prompt, user_prompt)
            
        except Exception as e:
            self.logger.error(f"Document information extraction failed: {str(e)}")
            return {"error": str(e)}
    
    def _get_legal_system_prompt(self, agent_type: str, content_type: str) -> str:
        """Get system prompt for legal content generation"""
        base_prompt = """You are an expert legal AI assistant specialized in drafting high-quality legal documents and clauses. 
        You have deep knowledge of US corporate law, securities law, and commercial transactions.
        
        Your responses should be:
        - Legally accurate and professional
        - Clear and unambiguous
        - Appropriate for the jurisdiction and context
        - Compliant with standard legal practices
        
        Always include appropriate disclaimers and note when legal review is recommended."""
        
        if agent_type == "clause_crafter":
            return base_prompt + f"""
            
            You are specifically focused on drafting individual clauses for legal documents.
            For {content_type} clauses:
            - Use precise legal language
            - Include appropriate defined terms
            - Consider both parties' interests
            - Flag any unusual or high-risk provisions
            - Provide alternatives when appropriate
            """
        
        elif agent_type == "planning":
            return base_prompt + """
            
            You are focused on legal document structure and planning.
            - Organize clauses logically
            - Identify dependencies between sections
            - Ensure comprehensive coverage
            - Plan for proper cross-references
            """
        
        elif agent_type == "compliance":
            return base_prompt + """
            
            You are focused on legal compliance and risk analysis.
            - Identify potential legal risks
            - Check for regulatory compliance
            - Flag ambiguous or problematic language
            - Suggest improvements for clarity and enforceability
            """
        
        return base_prompt
    
    def _build_legal_user_prompt(self, content_type: str, parameters: Dict[str, Any]) -> str:
        """Build user prompt for legal content generation"""
        prompt_parts = [f"Please generate a {content_type} with the following parameters:"]
        
        for key, value in parameters.items():
            if value is not None:
                prompt_parts.append(f"- {key}: {value}")
        
        # Add specific instructions based on content type
        if content_type == "clause":
            prompt_parts.append("\nEnsure the clause is:")
            prompt_parts.append("- Legally enforceable")
            prompt_parts.append("- Clear and unambiguous")
            prompt_parts.append("- Appropriate for the document type")
            prompt_parts.append("- Include proper variable placeholders in [BRACKETS]")
        
        elif content_type == "section":
            prompt_parts.append("\nEnsure the section is:")
            prompt_parts.append("- Well-structured with appropriate headings")
            prompt_parts.append("- Comprehensive for the topic")
            prompt_parts.append("- Properly cross-referenced")
            prompt_parts.append("- Include variable placeholders in [BRACKETS]")
        
        elif content_type == "document":
            prompt_parts.append("\nEnsure the document is:")
            prompt_parts.append("- Complete and professional")
            prompt_parts.append("- Properly formatted with sections and subsections")
            prompt_parts.append("- Include all necessary boilerplate")
            prompt_parts.append("- Use variable placeholders in [BRACKETS] for customization")
        
        return "\n".join(prompt_parts)
    
    def _get_analysis_system_prompt(self, analysis_type: str) -> str:
        """Get system prompt for document analysis"""
        base_prompt = """You are an expert legal document analyst with deep knowledge of US law and legal practice.
        
        Your analysis should be:
        - Thorough and accurate
        - Focused on practical legal implications
        - Clear and actionable
        - Risk-aware and compliance-focused"""
        
        if analysis_type == "compliance":
            return base_prompt + """
            
            Focus on compliance analysis:
            - Identify potential legal risks
            - Check for regulatory compliance issues
            - Flag ambiguous or problematic language
            - Assess enforceability concerns
            - Suggest specific improvements
            """
        
        elif analysis_type == "risk":
            return base_prompt + """
            
            Focus on risk analysis:
            - Identify high-risk provisions
            - Assess potential liability exposure
            - Evaluate termination and default scenarios
            - Consider enforcement challenges
            - Suggest risk mitigation strategies
            """
        
        elif analysis_type == "structure":
            return base_prompt + """
            
            Focus on document structure:
            - Evaluate organization and flow
            - Check for missing standard provisions
            - Assess cross-reference accuracy
            - Identify redundancy or inconsistencies
            - Suggest structural improvements
            """
        
        return base_prompt
    
    async def validate_api_key(self) -> bool:
        """Validate that the API key is working"""
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            self.logger.error(f"API key validation failed: {str(e)}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about available models and configuration"""
        return {
            "model_config": self.model_config,
            "available_models": list(set(config["model"] for config in self.model_config.values())),
            "agent_types": list(self.model_config.keys())
        }


# Global service instance
_openai_service = None


def get_openai_service() -> OpenAIService:
    """Get or create global OpenAI service instance"""
    global _openai_service
    if _openai_service is None:
        _openai_service = OpenAIService()
    return _openai_service


async def test_openai_connection() -> bool:
    """Test OpenAI connection"""
    service = get_openai_service()
    return await service.validate_api_key() 