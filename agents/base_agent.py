"""
Base Agent Architecture for Legal Drafting System
Provides foundation for all specialized agents with state management and execution framework
"""

import logging
import uuid
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class AgentStatus(Enum):
    """Agent execution status"""
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentType(Enum):
    """Types of agents in the system"""
    INTAKE = "intake"
    TEMPLATE_SELECTOR = "template_selector"
    PLANNING = "planning"
    CLAUSE_CRAFTER = "clause_crafter"
    COMPLIANCE = "compliance"
    ORCHESTRATOR = "orchestrator"


@dataclass
class AgentState:
    """Comprehensive state management for agent execution"""
    # Core identification
    agent_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    agent_type: AgentType = AgentType.INTAKE
    agent_name: str = "BaseAgent"
    
    # Execution state
    status: AgentStatus = AgentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Data flow
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    
    # Execution tracking
    reasoning: List[str] = field(default_factory=list)
    decisions: List[Dict[str, Any]] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # Quality metrics
    confidence_score: float = 0.0
    quality_score: float = 0.0
    execution_time: float = 0.0
    
    # Human interaction
    requires_human_input: bool = False
    human_feedback: Dict[str, Any] = field(default_factory=dict)
    
    def add_reasoning(self, reasoning: str):
        """Add reasoning step to execution trace"""
        self.reasoning.append(f"[{datetime.now().isoformat()}] {reasoning}")
    
    def add_decision(self, decision: str, rationale: str, confidence: float = 0.0):
        """Record decision with rationale"""
        self.decisions.append({
            "timestamp": datetime.now().isoformat(),
            "decision": decision,
            "rationale": rationale,
            "confidence": confidence
        })
    
    def add_error(self, error: str):
        """Add error to tracking"""
        self.errors.append(f"[{datetime.now().isoformat()}] {error}")
        logger.error(f"Agent {self.agent_name}: {error}")
    
    def add_warning(self, warning: str):
        """Add warning to tracking"""
        self.warnings.append(f"[{datetime.now().isoformat()}] {warning}")
        logger.warning(f"Agent {self.agent_name}: {warning}")
    
    def mark_started(self):
        """Mark agent as started"""
        self.status = AgentStatus.ACTIVE
        self.started_at = datetime.now()
    
    def mark_completed(self, confidence: float = 0.0, quality: float = 0.0):
        """Mark agent as completed with metrics"""
        self.status = AgentStatus.COMPLETED
        self.completed_at = datetime.now()
        self.confidence_score = confidence
        self.quality_score = quality
        
        if self.started_at:
            self.execution_time = (self.completed_at - self.started_at).total_seconds()
    
    def mark_failed(self, error: str):
        """Mark agent as failed"""
        self.status = AgentStatus.FAILED
        self.completed_at = datetime.now()
        self.add_error(error)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for serialization"""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type.value,
            "agent_name": self.agent_name,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "context": self.context,
            "reasoning": self.reasoning,
            "decisions": self.decisions,
            "errors": self.errors,
            "warnings": self.warnings,
            "confidence_score": self.confidence_score,
            "quality_score": self.quality_score,
            "execution_time": self.execution_time,
            "requires_human_input": self.requires_human_input,
            "human_feedback": self.human_feedback
        }


class BaseAgent(ABC):
    """Base class for all agents in the legal drafting system"""
    
    def __init__(self, agent_type: AgentType, agent_name: str):
        self.agent_type = agent_type
        self.agent_name = agent_name
        self.logger = logging.getLogger(f"{__name__}.{agent_name}")
        
        # Agent configuration
        self.config = {
            "timeout": 120,  # seconds
            "max_retries": 3,
            "confidence_threshold": 0.7,
            "quality_threshold": 0.6
        }
    
    def create_state(self, input_data: Dict[str, Any] = None) -> AgentState:
        """Create new agent state"""
        return AgentState(
            agent_type=self.agent_type,
            agent_name=self.agent_name,
            input_data=input_data or {}
        )
    
    async def execute(self, state: AgentState) -> AgentState:
        """Execute agent with comprehensive error handling and tracking"""
        try:
            self.logger.info(f"Starting {self.agent_name} execution")
            state.mark_started()
            
            # Validate input
            validation_result = await self.validate_input(state)
            if not validation_result.get("valid", False):
                state.mark_failed(f"Input validation failed: {validation_result.get('error', 'Unknown error')}")
                return state
            
            # Execute core logic
            result_state = await self.execute_core(state)
            
            # Validate output
            output_validation = await self.validate_output(result_state)
            if not output_validation.get("valid", False):
                result_state.add_warning(f"Output validation issues: {output_validation.get('warnings', [])}")
            
            # Calculate metrics
            confidence = await self.calculate_confidence(result_state)
            quality = await self.calculate_quality(result_state)
            
            result_state.mark_completed(confidence, quality)
            
            self.logger.info(f"Completed {self.agent_name} execution - "
                           f"Confidence: {confidence:.2f}, Quality: {quality:.2f}")
            
            return result_state
            
        except Exception as e:
            error_msg = f"Agent execution failed: {str(e)}"
            state.mark_failed(error_msg)
            self.logger.error(error_msg, exc_info=True)
            return state
    
    @abstractmethod
    async def execute_core(self, state: AgentState) -> AgentState:
        """Core execution logic to be implemented by each agent"""
        pass
    
    async def validate_input(self, state: AgentState) -> Dict[str, Any]:
        """Validate input data - override in subclasses for specific validation"""
        return {"valid": True}
    
    async def validate_output(self, state: AgentState) -> Dict[str, Any]:
        """Validate output data - override in subclasses for specific validation"""
        return {"valid": True}
    
    async def calculate_confidence(self, state: AgentState) -> float:
        """Calculate confidence score for agent output"""
        # Basic confidence calculation based on execution success
        if state.status == AgentStatus.COMPLETED and not state.errors:
            return 0.8  # Base confidence
        elif state.warnings:
            return 0.6  # Lower confidence with warnings
        else:
            return 0.3  # Low confidence with errors
    
    async def calculate_quality(self, state: AgentState) -> float:
        """Calculate quality score for agent output"""
        # Basic quality calculation
        if state.status == AgentStatus.COMPLETED:
            return max(0.0, 1.0 - (len(state.errors) * 0.3) - (len(state.warnings) * 0.1))
        else:
            return 0.0
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities and configuration"""
        return {
            "agent_type": self.agent_type.value,
            "agent_name": self.agent_name,
            "config": self.config,
            "supported_operations": self.get_supported_operations()
        }
    
    def get_supported_operations(self) -> List[str]:
        """Return list of supported operations - override in subclasses"""
        return ["execute"]
    
    def update_config(self, config: Dict[str, Any]):
        """Update agent configuration"""
        self.config.update(config)
        self.logger.info(f"Updated {self.agent_name} configuration: {config}")


class AgentRegistry:
    """Registry for managing agent instances and communication"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.agent_states: Dict[str, AgentState] = {}
        self.logger = logging.getLogger(f"{__name__}.AgentRegistry")
    
    def register_agent(self, agent: BaseAgent) -> str:
        """Register agent in the system"""
        agent_id = str(uuid.uuid4())
        self.agents[agent_id] = agent
        self.logger.info(f"Registered agent: {agent.agent_name} with ID: {agent_id}")
        return agent_id
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get agent by ID"""
        return self.agents.get(agent_id)
    
    def get_agent_by_type(self, agent_type: AgentType) -> Optional[BaseAgent]:
        """Get agent by type (first match)"""
        for agent in self.agents.values():
            if agent.agent_type == agent_type:
                return agent
        return None
    
    def store_state(self, state: AgentState):
        """Store agent state"""
        self.agent_states[state.agent_id] = state
    
    def get_state(self, agent_id: str) -> Optional[AgentState]:
        """Get stored agent state"""
        return self.agent_states.get(agent_id)
    
    def get_all_states(self) -> List[AgentState]:
        """Get all stored states"""
        return list(self.agent_states.values())
    
    def cleanup_states(self, max_age_hours: int = 24):
        """Clean up old states"""
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        to_remove = []
        
        for agent_id, state in self.agent_states.items():
            if state.created_at.timestamp() < cutoff_time:
                to_remove.append(agent_id)
        
        for agent_id in to_remove:
            del self.agent_states[agent_id]
        
        self.logger.info(f"Cleaned up {len(to_remove)} old agent states")


# Global registry instance
global_registry = AgentRegistry()


def get_registry() -> AgentRegistry:
    """Get the global agent registry"""
    return global_registry


class AgentCommunicationProtocol:
    """Protocol for agent-to-agent communication"""
    
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        self.logger = logging.getLogger(f"{__name__}.AgentCommunicationProtocol")
    
    async def send_message(self, from_agent_id: str, to_agent_type: AgentType, 
                          message: Dict[str, Any]) -> Dict[str, Any]:
        """Send message between agents"""
        try:
            target_agent = self.registry.get_agent_by_type(to_agent_type)
            if not target_agent:
                raise ValueError(f"No agent found for type: {to_agent_type}")
            
            # Create communication state
            comm_state = AgentState(
                agent_type=to_agent_type,
                agent_name=target_agent.agent_name,
                input_data=message
            )
            
            # Execute target agent
            result_state = await target_agent.execute(comm_state)
            
            self.logger.info(f"Message sent from {from_agent_id} to {to_agent_type.value}")
            
            return result_state.output_data
            
        except Exception as e:
            self.logger.error(f"Agent communication failed: {str(e)}")
            return {"error": str(e)}
    
    async def broadcast_message(self, from_agent_id: str, agent_types: List[AgentType], 
                               message: Dict[str, Any]) -> Dict[AgentType, Dict[str, Any]]:
        """Broadcast message to multiple agents"""
        results = {}
        
        for agent_type in agent_types:
            try:
                result = await self.send_message(from_agent_id, agent_type, message)
                results[agent_type] = result
            except Exception as e:
                results[agent_type] = {"error": str(e)}
        
        return results 