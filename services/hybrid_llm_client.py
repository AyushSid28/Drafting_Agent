"""
Hybrid LLM Client - Switch between OpenAI and AWS Bedrock

This module provides a unified interface for LLM operations that can switch between
OpenAI and AWS Bedrock based on configuration settings.
"""

import logging
import os
from typing import Dict, Any, Optional
from config import config
from .openai_client import OpenAIClient
from .bedrock_client import BedrockClient

class HybridLLMClient:
    """Hybrid LLM client that switches between OpenAI and Bedrock"""
    # ... (full class code from Pipeline/src/integrations/hybrid_llm_client.py, with import paths updated) 