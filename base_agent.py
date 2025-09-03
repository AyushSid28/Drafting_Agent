from typing import Any, Dict
from pydantic import BaseModel

class AgentState(BaseModel):
    input_data: Dict[str, Any] = {}
    output_data: Dict[str, Any] = {}
    metrics: Dict[str, Any] = {}
    error: str = ""

class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self.metrics = {}
        self.error = ""
    def process(self, state: AgentState) -> AgentState:
        raise NotImplementedError("Each agent must implement its own process method.") 