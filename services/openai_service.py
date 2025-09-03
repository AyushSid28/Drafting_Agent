"""
OpenAI Service for Dynamic SPA Generation

Provides AI-powered legal document generation with fallback templates
when API access is unavailable.
"""

import os
import logging
import asyncio
from typing import Dict, Any, AsyncGenerator, Optional, List
from enum import Enum

# LangSmith imports
from services.langsmith_service import (
    trace_llm_call, 
    get_wrapped_openai_client,
    create_trace_metadata,
    create_trace_tags,
    langsmith_config
)

# Set up logging
logger = logging.getLogger(__name__)

class AgentType(Enum):
    DRAFTING = "drafting"
    COMPLIANCE = "compliance"
    RESEARCH = "research"
    VALIDATION = "validation"
    RISK = "risk"

class AgentStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"

class OpenAIService:
    def __init__(self):
        """Initialize OpenAI service with API key detection"""
        
        # Check for OpenAI API key
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.has_api_access = bool(self.api_key)
        
        if self.has_api_access:
            try:
                import openai
                raw_client = openai.OpenAI(api_key=self.api_key)
                # Wrap client with LangSmith tracing
                self.client = get_wrapped_openai_client(raw_client)
                logger.info("✅ OpenAI API access configured with LangSmith tracing")
            except ImportError:
                logger.warning("⚠️ OpenAI package not installed. Using template mode.")
                self.has_api_access = False
            except Exception as e:
                logger.warning(f"⚠️ OpenAI API setup failed: {e}. Using template mode.")
                self.has_api_access = False
        else:
            logger.warning("⚠️ No OpenAI API key found. Using template generation mode.")
        
        # Agent configuration
        self.legal_agents = {
            AgentType.DRAFTING: {
                "name": "Drafting Agent",
                "description": "Creates document structure and content",
                "avatar": "✍️",
                "color": "bg-blue-500"
            },
            AgentType.COMPLIANCE: {
                "name": "Compliance Agent", 
                "description": "Ensures regulatory compliance",
                "avatar": "⚖️",
                "color": "bg-green-500"
            },
            AgentType.RESEARCH: {
                "name": "Research Agent",
                "description": "Finds relevant legal precedents", 
                "avatar": "🔍",
                "color": "bg-purple-500"
            },
            AgentType.VALIDATION: {
                "name": "Validation Agent",
                "description": "Reviews document completeness",
                "avatar": "✅", 
                "color": "bg-yellow-500"
            },
            AgentType.RISK: {
                "name": "Risk Agent",
                "description": "Identifies legal risks",
                "avatar": "⚠️",
                "color": "bg-red-500"
            }
        }

    @trace_llm_call("openai_completion_async")
    async def generate_completion_async(self, prompt: str, temperature: float = 0.7, max_tokens: int = 4000) -> str:
        """
        Generate completion using OpenAI API asynchronously (non-blocking)
        
        Args:
            prompt: The prompt for generation
            temperature: Randomness (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text content
        """
        
        if self.has_api_access:
            try:
                # Use AsyncOpenAI for non-blocking calls
                import openai
                raw_async_client = openai.AsyncOpenAI(api_key=self.api_key)
                async_client = get_wrapped_openai_client(raw_async_client)
                
                response = await async_client.chat.completions.create(
                    model="gpt-4.1-mini",  # Using gpt-4.1-mini for faster performance
                    messages=[
                        {"role": "system", "content": "You are an expert M&A lawyer drafting sophisticated legal documents."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
                
            except Exception as e:
                logger.warning(f"⚠️ Async OpenAI API error: {e}. Using enhanced template fallback.")
                # Throw exception to force enhanced template usage in main generator
                raise Exception(f"Async OpenAI API failed: {e}")
        else:
            # No API access - throw exception to force enhanced template usage in main generator
            raise Exception("No OpenAI API key available. Using enhanced comprehensive templates.")

    @trace_llm_call("openai_completion_sync")
    def generate_completion(self, prompt: str, temperature: float = 0.7, max_tokens: int = 4000) -> str:
        """
        Generate completion using OpenAI API or fallback templates
        
        Args:
            prompt: The prompt for generation
            temperature: Randomness (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text content
        """
        
        if self.has_api_access:
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4.1-mini",  # Changed from gpt-4 to gpt-4.1-mini for faster performance
                    messages=[
                        {"role": "system", "content": "You are an expert M&A lawyer drafting sophisticated legal documents."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
                
            except Exception as e:
                logger.warning(f"⚠️ OpenAI API error: {e}. Using enhanced template fallback.")
                # Throw exception to force enhanced template usage in main generator
                raise Exception(f"OpenAI API failed: {e}")
        else:
            # No API access - throw exception to force enhanced template usage in main generator
            raise Exception("No OpenAI API key available. Using enhanced comprehensive templates.")

    def _generate_template_fallback(self, prompt: str) -> str:
        """Generate template-based content when API is unavailable"""
        
        prompt_lower = prompt.lower()
        
        # LOI Analysis fallback
        if "loi" in prompt_lower and "analysis" in prompt_lower:
            return '''
{
    "chain_of_thought": "This LOI represents a stock purchase transaction in the manufacturing sector with strategic acquisition characteristics.",
    "transaction_type": "stock_purchase",
    "buyer_name": "",
    "seller_name": "", 
    "target_company": "",
    "purchase_price": "$[PURCHASE_PRICE]",
    "industry": "Manufacturing",
    "jurisdiction": "Delaware",
    "key_assets": ["Manufacturing facilities", "Customer relationships", "Intellectual property"],
    "regulatory_considerations": ["Antitrust clearance", "Environmental compliance"],
    "closing_conditions": ["Due diligence completion", "Regulatory approvals"],
    "due_diligence_items": ["Financial records", "Environmental compliance", "Legal matters"],
    "special_provisions": ["Indemnification", "Escrow arrangements", "Post-closing covenants"],
    "complexity_score": 8
}
'''
        
        # Definitions section fallback
        elif "definitions" in prompt_lower:
            return '''
## ARTICLE 1 - DEFINITIONS AND INTERPRETATION

### 1.1 Defined Terms

For purposes of this Agreement, the following terms have the meanings set forth below:

**"Agreement"** means this Sales Purchase Agreement, as it may be amended, modified or supplemented from time to time in accordance with the terms hereof.

**"Business Day"** means any day that is not a Saturday, Sunday or other day on which commercial banks in New York, New York are authorized or required by Law to remain closed.

**"Buyer"** means ACQUIRER CORPORATION, a Delaware corporation.

**"Company"** means TARGET COMPANY, INC., a Delaware corporation.

**"Purchase Price"** means the aggregate purchase price for the Shares as set forth in Section 2.2.

**"Seller"** means TARGET HOLDINGS, LLC, a Delaware limited liability company.

**"Shares"** means all of the issued and outstanding capital stock of the Company.

[Additional sophisticated definitions would continue...]
'''
        
        # Purchase and Sale section fallback
        elif "purchase" in prompt_lower and "sale" in prompt_lower:
            return '''
## ARTICLE 2 - PURCHASE AND SALE

### 2.1 Purchase and Sale of Shares

Subject to the terms and conditions of this Agreement, at the Closing, Seller shall sell to Buyer, and Buyer shall purchase from Seller, all of the Shares, free and clear of all Liens, for the Purchase Price.

### 2.2 Purchase Price

The aggregate purchase price for the Shares shall be [PURCHASE_PRICE] (the "Purchase Price"), subject to adjustment as provided in Article 3.

### 2.3 Closing

The closing of the transactions contemplated by this Agreement shall take place at [LOCATION], at [TIME], on the third (3rd) Business Day after satisfaction or waiver of all conditions precedent set forth in Article 8.

[Additional detailed provisions would continue...]
'''
        
        # Representations section fallback
        elif "representations" in prompt_lower and "company" in prompt_lower:
            return '''
## ARTICLE 4 - REPRESENTATIONS AND WARRANTIES OF THE COMPANY

The Company represents and warrants to Buyer that each of the statements contained in this Article 4 is true and correct:

### 4.1 Organization and Corporate Power

The Company is a corporation duly organized, validly existing and in good standing under the laws of the State of Delaware.

### 4.2 Authorization

The Company has full corporate power and authority to execute and deliver this Agreement and to perform its obligations hereunder.

### 4.3 Financial Statements

The Company has delivered to Buyer true and complete copies of its audited financial statements, which fairly present the financial condition of the Company.

[Additional comprehensive representations would continue...]
'''
        
        # Indemnification section fallback
        elif "indemnification" in prompt_lower:
            return '''
## ARTICLE 9 - INDEMNIFICATION

### 9.1 Survival

The representations and warranties contained in this Agreement shall survive the Closing for a period of eighteen (18) months.

### 9.2 Indemnification by Seller

Seller agrees to indemnify and hold harmless Buyer against any and all Losses based upon any inaccuracy in or breach of any representations or warranties of the Company or Seller.

### 9.3 Limitations

No indemnification shall be required until the aggregate amount of all Losses exceeds $100,000, and then only for amounts in excess thereof.

[Additional sophisticated indemnification provisions would continue...]
'''
        
        # Generic legal content fallback
        else:
            return '''
### Professional Legal Provision

This section contains sophisticated legal provisions that would be dynamically generated based on the specific transaction characteristics and industry requirements. The content would include:

- Detailed subsections addressing key legal considerations
- Industry-specific compliance requirements  
- Risk allocation and protection mechanisms
- Professional legal language appropriate for the transaction complexity
- Cross-references to other relevant sections
- Schedules and exhibits as needed

[With full API access, this would be replaced with comprehensive, transaction-specific content]
'''

    async def generate_streaming_content(self, prompt: str, agent_type: AgentType) -> AsyncGenerator[str, None]:
        """Generate streaming content for real-time display"""
        
        agent_info = self.legal_agents[agent_type]
        
        if self.has_api_access:
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4.1-mini",
                    messages=[
                        {"role": "system", "content": f"You are a {agent_info['description']} working on legal document generation."},
                        {"role": "user", "content": prompt}
                    ],
                    stream=True,
                    temperature=0.3
                )
                
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
                        await asyncio.sleep(0.1)  # Simulate realistic typing speed
                        
            except Exception as e:
                logger.warning(f"⚠️ Streaming API error: {e}. Using template mode.")
                # Fallback to template content
                content = self._generate_template_fallback(prompt)
                for char in content:
                    yield char
                    await asyncio.sleep(0.02)  # Simulate typing
        else:
            # Template mode streaming
            content = self._generate_template_fallback(prompt)
            for char in content:
                yield char
                await asyncio.sleep(0.02)  # Simulate realistic typing speed

    def get_agent_info(self, agent_type: AgentType) -> Dict[str, Any]:
        """Get information about a specific agent"""
        return self.legal_agents.get(agent_type, {})

    def get_all_agents(self) -> Dict[AgentType, Dict[str, Any]]:
        """Get information about all available agents"""
        return self.legal_agents.copy()

    def is_api_available(self) -> bool:
        """Check if OpenAI API is available"""
        return self.has_api_access

    def get_service_status(self) -> Dict[str, Any]:
        """Get current service status"""
        return {
            "api_available": self.has_api_access,
            "service_mode": "API" if self.has_api_access else "Template",
            "agents_count": len(self.legal_agents),
            "api_key_configured": bool(self.api_key)
        }

# Legacy method aliases for backward compatibility
class LLMService(OpenAIService):
    """Alias for backward compatibility"""
    pass 