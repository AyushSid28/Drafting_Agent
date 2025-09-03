"""
AWS Bedrock Client Integration - Cost-effective LLM operations

This module handles all AWS Bedrock API operations for document processing and analysis.
Uses Anthropic's Claude models (Haiku and Sonnet) for cost-effective LLM operations.
"""

import logging
import os
import json
import time
from typing import Dict, Any, List, Optional
import boto3
from botocore.exceptions import ClientError
from botocore.config import Config

class BedrockClient:
    """AWS Bedrock client for cost-effective document processing operations"""
    
    def __init__(self, region_name: Optional[str] = None):
        """Initialize Bedrock client"""
        self.logger = logging.getLogger("BedrockClient")
        self.region_name = region_name or os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
        self.client = None
        self._setup_client()
        
        # Model configurations for different use cases
        self.model_configs = {
            "haiku": {
                "model_id": "anthropic.claude-3-haiku-20240307-v1:0",
                "max_tokens": 4096,
                "temperature": 0.1,
                "cost_per_1k_input": 0.00025,  # $0.25 per 1M input tokens
                "cost_per_1k_output": 0.00125   # $1.25 per 1M output tokens
            },
            "sonnet": {
                "model_id": "anthropic.claude-3-sonnet-20240229-v1:0",
                "max_tokens": 4096,
                "temperature": 0.1,
                "cost_per_1k_input": 0.003,    # $3.00 per 1M input tokens
                "cost_per_1k_output": 0.015     # $15.00 per 1M output tokens
            },
            "opus": {
                "model_id": "anthropic.claude-3-opus-20240229-v1:0",
                "max_tokens": 4096,
                "temperature": 0.1,
                "cost_per_1k_input": 0.015,    # $15.00 per 1M input tokens
                "cost_per_1k_output": 0.075     # $75.00 per 1M output tokens
            }
        }
    
    def _setup_client(self):
        """Setup Bedrock client with fast timeout for quick fallback"""
        try:
            # Quick check for AWS credentials
            aws_key = os.getenv('AWS_ACCESS_KEY_ID')
            aws_secret = os.getenv('AWS_SECRET_ACCESS_KEY')
            
            if not aws_key or not aws_secret:
                self.logger.warning("AWS credentials not found. Skipping Bedrock initialization.")
                self.client = None
                return
            
            # Initialize with shorter timeout for faster fallback
            self.client = boto3.client(
                'bedrock-runtime',
                region_name=self.region_name,
                aws_access_key_id=aws_key,
                aws_secret_access_key=aws_secret,
                config=Config(
                    read_timeout=10,  # 10 second timeout instead of default 60
                    connect_timeout=5,  # 5 second connection timeout
                    retries={'max_attempts': 1}  # Only 1 retry attempt
                )
            )
            self.logger.info(f"✅ Bedrock client initialized successfully in {self.region_name}")
        except Exception as e:
            self.logger.warning(f"⚠️ Failed to initialize Bedrock client: {e}. Will use OpenAI fallback.")
            self.client = None
    
    def is_available(self) -> bool:
        """Check if Bedrock client is available"""
        return self.client is not None
    
    def _invoke_model(self, model_id: str, prompt: str, max_tokens: int = 4096, temperature: float = 0.1) -> Dict[str, Any]:
        """Invoke Bedrock model with proper error handling"""
        if not self.client:
            raise Exception("Bedrock client not initialized")
        
        try:
            # Prepare the request body for Claude
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            # Invoke the model
            response = self.client.invoke_model(
                modelId=model_id,
                body=json.dumps(request_body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
            
            return {
                "content": response_body['content'][0]['text'],
                "usage": {
                    "input_tokens": response_body.get('usage', {}).get('input_tokens', 0),
                    "output_tokens": response_body.get('usage', {}).get('output_tokens', 0)
                }
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            self.logger.error(f"Bedrock API error: {error_code} - {error_message}")
            raise Exception(f"Bedrock API error: {error_message}")
        except Exception as e:
            self.logger.error(f"Error invoking Bedrock model: {e}")
            raise
    
    def _calculate_cost(self, model_type: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate the cost of the API call"""
        config = self.model_configs.get(model_type, self.model_configs["haiku"])
        
        input_cost = (input_tokens / 1000) * config["cost_per_1k_input"]
        output_cost = (output_tokens / 1000) * config["cost_per_1k_output"]
        
        return input_cost + output_cost
    
    async def classify_document(self, content: str, use_haiku: bool = True) -> Dict[str, Any]:
        """Classify document type using Bedrock (Haiku for cost efficiency)"""
        model_type = "haiku" if use_haiku else "sonnet"
        config = self.model_configs[model_type]
        
        prompt = f"""
        Analyze the following legal document content and classify it into one of these types:
        - securities_offering_term_sheet
        - term_sheet
        - contract
        - litigation
        - patent
        - regulatory_filing
        - merger_acquisition
        - loan_agreement
        - prospectus
        - asset_backed_securities
        - credit_card_trust
        - unknown
        
        Document content:
        {content[:2000]}...
        
        Return only the classification type and confidence score (0-1).
        Format: type|confidence|reasoning
        """
        
        try:
            start_time = time.time()
            response = self._invoke_model(
                model_id=config["model_id"],
                prompt=prompt,
                max_tokens=100,
                temperature=0.1
            )
            end_time = time.time()
            
            result = response["content"].strip()
            parts = result.split('|')
            
            if len(parts) >= 2:
                doc_type_str = parts[0].strip()
                confidence = float(parts[1].strip())
                reasoning = parts[2].strip() if len(parts) > 2 else ""
                
                # Calculate cost
                total_cost = self._calculate_cost(
                    model_type,
                    response["usage"]["input_tokens"],
                    response["usage"]["output_tokens"]
                )
                
                return {
                    "document_type": doc_type_str,
                    "confidence": confidence,
                    "reasoning": [reasoning] if reasoning else [],
                    "model_used": model_type,
                    "cost_usd": total_cost,
                    "processing_time_ms": int((end_time - start_time) * 1000),
                    "tokens_used": response["usage"]["input_tokens"] + response["usage"]["output_tokens"]
                }
            
            return {
                "document_type": "unknown",
                "confidence": 0.0,
                "reasoning": ["Classification failed"],
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
            
        except Exception as e:
            self.logger.error(f"Error classifying document: {e}")
            return {
                "document_type": "unknown",
                "confidence": 0.0,
                "reasoning": [f"Classification error: {str(e)}"],
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
    
    async def generate_enhanced_annotation(self, content: str, filename: str, use_haiku: bool = False) -> Dict[str, Any]:
        """Generate comprehensive annotation using Bedrock (Sonnet for quality)"""
        model_type = "haiku" if use_haiku else "sonnet"
        config = self.model_configs[model_type]
        
        prompt = f"""
        Analyze the following legal document and create a comprehensive annotation.
        
        Document: {filename}
        Content: {content[:3000]}...
        
        Create a detailed annotation with the following structure:
        1. Document classification (type, confidence, reasoning)
        2. Transaction overview (issuer, type, offerings, dates, size)
        3. Key parties involved
        4. Securities terms and conditions
        5. Important dates and deadlines
        6. Pricing terms and financial details
        7. Offering structure and mechanics
        8. Regulatory information and compliance
        9. Financial metrics and ratios
        10. Quality assessment and completeness
        
        Return the annotation as a structured JSON object.
        """
        
        try:
            start_time = time.time()
            response = self._invoke_model(
                model_id=config["model_id"],
                prompt=prompt,
                max_tokens=2000,
                temperature=0.1
            )
            end_time = time.time()
            
            # Calculate cost
            total_cost = self._calculate_cost(
                model_type,
                response["usage"]["input_tokens"],
                response["usage"]["output_tokens"]
            )
            
            return {
                "annotation": response["content"],
                "model_used": model_type,
                "cost_usd": total_cost,
                "processing_time_ms": int((end_time - start_time) * 1000),
                "tokens_used": response["usage"]["input_tokens"] + response["usage"]["output_tokens"]
            }
            
        except Exception as e:
            self.logger.error(f"Error generating annotation: {e}")
            return {
                "error": str(e),
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
    
    async def evaluate_quality(self, agent_name: str, output: Dict[str, Any], use_haiku: bool = True) -> Dict[str, Any]:
        """Evaluate quality of agent output using Bedrock"""
        model_type = "haiku" if use_haiku else "sonnet"
        config = self.model_configs[model_type]
        
        prompt = f"""
        Evaluate the quality of {agent_name} agent output:
        
        Output: {str(output)[:1000]}...
        
        Evaluate based on:
        1. Completeness (0-1)
        2. Accuracy (0-1)
        3. Relevance (0-1)
        4. Consistency (0-1)
        
        Return: passed|quality_score|failed_checks|recommendations
        """
        
        try:
            start_time = time.time()
            response = self._invoke_model(
                model_id=config["model_id"],
                prompt=prompt,
                max_tokens=200,
                temperature=0.1
            )
            end_time = time.time()
            
            result = response["content"].strip()
            parts = result.split('|')
            
            if len(parts) >= 2:
                passed = parts[0].strip().lower() == "true"
                quality_score = float(parts[1].strip())
                failed_checks = parts[2].strip().split(',') if len(parts) > 2 else []
                recommendations = parts[3].strip().split(',') if len(parts) > 3 else []
                
                # Calculate cost
                total_cost = self._calculate_cost(
                    model_type,
                    response["usage"]["input_tokens"],
                    response["usage"]["output_tokens"]
                )
                
                return {
                    "passed": passed,
                    "quality_score": quality_score,
                    "failed_checks": failed_checks,
                    "recommendations": recommendations,
                    "model_used": model_type,
                    "cost_usd": total_cost,
                    "processing_time_ms": int((end_time - start_time) * 1000),
                    "tokens_used": response["usage"]["input_tokens"] + response["usage"]["output_tokens"]
                }
            
            return {
                "passed": False,
                "quality_score": 0.0,
                "failed_checks": ["Evaluation failed"],
                "recommendations": [],
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
            
        except Exception as e:
            self.logger.error(f"Error evaluating quality: {e}")
            return {
                "passed": False,
                "quality_score": 0.0,
                "failed_checks": [f"Evaluation error: {str(e)}"],
                "recommendations": [],
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
    
    async def generate_summary(self, content: str, document_type: str, use_haiku: bool = False) -> Dict[str, Any]:
        """Generate document summary using Bedrock"""
        model_type = "haiku" if use_haiku else "sonnet"
        config = self.model_configs[model_type]
        
        prompt = f"""
        Create a comprehensive summary of this {document_type} document.
        
        Document content:
        {content[:4000]}...
        
        Provide a detailed summary including:
        1. Key terms and conditions
        2. Important dates and deadlines
        3. Financial details and amounts
        4. Parties involved
        5. Risk factors and considerations
        6. Regulatory compliance information
        
        Format the summary in clear sections with bullet points.
        """
        
        try:
            start_time = time.time()
            response = self._invoke_model(
                model_id=config["model_id"],
                prompt=prompt,
                max_tokens=2000,
                temperature=0.3
            )
            end_time = time.time()
            
            # Calculate cost
            total_cost = self._calculate_cost(
                model_type,
                response["usage"]["input_tokens"],
                response["usage"]["output_tokens"]
            )
            
            return {
                "summary": response["content"],
                "model_used": model_type,
                "cost_usd": total_cost,
                "processing_time_ms": int((end_time - start_time) * 1000),
                "tokens_used": response["usage"]["input_tokens"] + response["usage"]["output_tokens"]
            }
            
        except Exception as e:
            self.logger.error(f"Error generating summary: {e}")
            return {
                "error": str(e),
                "model_used": model_type,
                "cost_usd": 0.0,
                "processing_time_ms": 0,
                "tokens_used": 0
            }
    
    def get_cost_comparison(self) -> Dict[str, Any]:
        """Get cost comparison between models"""
        return {
            "haiku": {
                "input_cost_per_1k": self.model_configs["haiku"]["cost_per_1k_input"],
                "output_cost_per_1k": self.model_configs["haiku"]["cost_per_1k_output"],
                "total_cost_per_1k": self.model_configs["haiku"]["cost_per_1k_input"] + self.model_configs["haiku"]["cost_per_1k_output"]
            },
            "sonnet": {
                "input_cost_per_1k": self.model_configs["sonnet"]["cost_per_1k_input"],
                "output_cost_per_1k": self.model_configs["sonnet"]["cost_per_1k_output"],
                "total_cost_per_1k": self.model_configs["sonnet"]["cost_per_1k_input"] + self.model_configs["sonnet"]["cost_per_1k_output"]
            },
            "opus": {
                "input_cost_per_1k": self.model_configs["opus"]["cost_per_1k_input"],
                "output_cost_per_1k": self.model_configs["opus"]["cost_per_1k_output"],
                "total_cost_per_1k": self.model_configs["opus"]["cost_per_1k_input"] + self.model_configs["opus"]["cost_per_1k_output"]
            }
        } 

    def generate_completion(self, prompt: str, temperature: float = 0.1, max_tokens: int = 4000, model_type: str = "sonnet") -> str:
        """
        Generate text completion using Bedrock (unified interface for SPA generation)
        
        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            model_type: Model type ("haiku", "sonnet", "opus")
            
        Returns:
            Generated text content
        """
        try:
            config = self.model_configs.get(model_type, self.model_configs["sonnet"])
            
            response = self._invoke_model(
                model_id=config["model_id"],
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            # Calculate and log cost
            cost = self._calculate_cost(
                model_type,
                response["usage"]["input_tokens"],
                response["usage"]["output_tokens"]
            )
            
            self.logger.info(f"Bedrock generation - Model: {model_type}, Cost: ${cost:.4f}, "
                           f"Tokens: {response['usage']['input_tokens']}+{response['usage']['output_tokens']}")
            
            return response["content"]
            
        except Exception as e:
            self.logger.error(f"Error generating completion with Bedrock: {e}")
            raise 