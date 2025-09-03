"""
LangSmith Configuration Service

Centralized configuration and utilities for LangSmith tracing integration.
"""

import os
import logging
import asyncio
import inspect
from typing import Optional, Dict, Any
from functools import wraps
from langsmith import traceable
from langsmith.wrappers import wrap_openai


logger = logging.getLogger(__name__)


class LangSmithConfig:
    """LangSmith configuration management"""
    
    def __init__(self):
        self.api_key = os.getenv('LANGSMITH_API_KEY')
        self.project = os.getenv('LANGSMITH_PROJECT', 'legal-drafting-backend')
        self.tracing_enabled = os.getenv('LANGSMITH_TRACING', 'true').lower() == 'true'
        self.endpoint = os.getenv('LANGSMITH_ENDPOINT', 'https://api.smith.langchain.com')
        
        if self.tracing_enabled and not self.api_key:
            logger.warning("LangSmith tracing enabled but LANGSMITH_API_KEY not found")
            self.tracing_enabled = False
    
    def is_enabled(self) -> bool:
        """Check if LangSmith tracing is enabled and properly configured"""
        return self.tracing_enabled and bool(self.api_key)
    
    def get_project_name(self) -> str:
        """Get the project name for traces"""
        return self.project


# Global configuration instance
langsmith_config = LangSmithConfig()


def create_trace_metadata(session_id: Optional[str] = None, 
                         user_prompt: Optional[str] = None,
                         document_type: Optional[str] = None,
                         **kwargs) -> Dict[str, Any]:
    """Create standardized metadata for traces"""
    metadata = {
        "environment": "production",
        "service": "legal-drafting-backend",
    }
    
    if session_id:
        metadata["session_id"] = session_id
    if user_prompt:
        metadata["user_prompt"] = user_prompt[:100] + "..." if len(user_prompt) > 100 else user_prompt
    if document_type:
        metadata["document_type"] = document_type
    
    # Add any additional metadata
    metadata.update(kwargs)
    
    return metadata


def create_trace_tags(endpoint: Optional[str] = None, 
                     agent_type: Optional[str] = None,
                     operation: Optional[str] = None) -> list:
    """Create standardized tags for traces"""
    tags = ["legal-drafting", "fastapi"]
    
    if endpoint:
        tags.append(f"endpoint:{endpoint}")
    if agent_type:
        tags.append(f"agent:{agent_type}")
    if operation:
        tags.append(f"operation:{operation}")
    
    return tags


def trace_endpoint(endpoint_name: str, operation: str = None):
    """Decorator for tracing FastAPI endpoints"""
    def decorator(func):
        if not langsmith_config.is_enabled():
            return func
            
        @traceable(
            name=f"Endpoint: {endpoint_name}",
            project_name=langsmith_config.get_project_name(),
            tags=create_trace_tags(endpoint=endpoint_name, operation=operation)
        )
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract metadata from function arguments
            metadata = {"endpoint": endpoint_name}
            
            # Try to extract session_id if present
            if 'session_id' in kwargs:
                metadata['session_id'] = kwargs['session_id']
            elif len(args) > 0 and hasattr(args[0], 'path_params') and 'session_id' in args[0].path_params:
                metadata['session_id'] = args[0].path_params['session_id']
            
            # Try to extract other relevant parameters
            if 'user_prompt' in kwargs:
                metadata['user_prompt'] = kwargs['user_prompt'][:100] + "..." if len(str(kwargs['user_prompt'])) > 100 else str(kwargs['user_prompt'])
            if 'document_type' in kwargs:
                metadata['document_type'] = kwargs['document_type']
            if 'sync_session_id' in kwargs:
                metadata['sync_session_id'] = kwargs['sync_session_id']
            if 'file_id' in kwargs:
                metadata['file_id'] = kwargs['file_id']
            
            # Add metadata to current trace
            from langsmith import traceable
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def trace_agent_operation(agent_name: str, operation: str):
    """Decorator for tracing agent operations"""
    def decorator(func):
        if not langsmith_config.is_enabled():
            return func
            

        
        # Check if the function is async
        if inspect.iscoroutinefunction(func):
            @traceable(
                name=f"Agent: {agent_name} - {operation}",
                project_name=langsmith_config.get_project_name(),
                tags=create_trace_tags(agent_type=agent_name, operation=operation)
            )
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                return await func(*args, **kwargs)
            return async_wrapper
        else:
            @traceable(
                name=f"Agent: {agent_name} - {operation}",
                project_name=langsmith_config.get_project_name(),
                tags=create_trace_tags(agent_type=agent_name, operation=operation)
            )
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            return sync_wrapper
    return decorator


def trace_llm_call(operation_name: str):
    """Decorator for tracing individual LLM calls"""
    def decorator(func):
        if not langsmith_config.is_enabled():
            return func
            

        
        # Check if the function is async
        if inspect.iscoroutinefunction(func):
            @traceable(
                name=f"LLM: {operation_name}",
                project_name=langsmith_config.get_project_name(),
                tags=create_trace_tags(operation="llm_call")
            )
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                return await func(*args, **kwargs)
            return async_wrapper
        else:
            @traceable(
                name=f"LLM: {operation_name}",
                project_name=langsmith_config.get_project_name(),
                tags=create_trace_tags(operation="llm_call")
            )
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            return sync_wrapper
    return decorator


def get_wrapped_openai_client(openai_client):
    """Wrap OpenAI client with LangSmith tracing"""
    if not langsmith_config.is_enabled():
        return openai_client
    
    return wrap_openai(openai_client)