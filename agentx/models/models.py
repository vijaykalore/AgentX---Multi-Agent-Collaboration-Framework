from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime

class TaskRequest(BaseModel):
    task_id: str
    input_data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = {}

class AgentState(BaseModel):
    agent_id: str
    context: Dict[str, Any]
    history: List[Dict[str, Any]]
    status: str  # e.g., 'pending', 'running', 'completed', 'failed'

class AgentResponse(BaseModel):
    task_id: str
    output_data: Dict[str, Any]
    status: str
    errors: Optional[List[str]] = []

class MemoryRecord(BaseModel):
    agent_id: str
    conversation_id: str
    data: Dict[str, Any]
    timestamp: datetime