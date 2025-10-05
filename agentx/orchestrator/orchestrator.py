from agentx.agents.agent_manager import AgentManager
from agentx.models.models import TaskRequest, AgentState, AgentResponse
from typing import Dict, Any, Callable, Optional
import uuid
import threading
import time
from agentx.config import get_settings
from agentx.utils.persistence import JsonPersistence

class TaskNotFound(Exception):
    pass

class AgentOrchestrator:
    def __init__(self, agent_manager: AgentManager, on_state_update: Optional[Callable[[str, AgentState], None]] = None):
        self.agent_manager = agent_manager
        self.states: Dict[str, AgentState] = {}
        self._on_state_update = on_state_update
        self._metrics = {"submitted": 0, "completed": 0, "failed": 0}
        settings = get_settings()
        self._persist_enabled = settings.enable_persistence
        self._persistence = JsonPersistence(settings.persistence_path) if self._persist_enabled else None

    def _select_primary_agent(self, query: str) -> str:
        if 'contract' in query:
            return 'contract_review'
        if 'case' in query:
            return 'case_analysis'
        if 'risk' in query:
            return 'risk_analysis'
        return 'contract_review'

    def run_workflow_sync(self, task_request: TaskRequest) -> AgentResponse:
        task_id = task_request.task_id
        input_data = task_request.input_data
        conversation_id = str(uuid.uuid4())  # or use task_id
        self._metrics["submitted"] += 1

        query = input_data.get('query', '').lower()
        agent_name = self._select_primary_agent(query)

        agent = self.agent_manager.get_agent(agent_name)
        if not agent:
            return AgentResponse(task_id=task_id, output_data={}, status='failed', errors=['Agent not found'])

        # Initialize state
        state = AgentState(agent_id=agent_name, context=input_data, history=[], status='running')
        self.states[task_id] = state

        try:
            primary_result = agent.process_input(input_data, conversation_id)
            state.history.append({"primary": primary_result})
            if self._on_state_update:
                self._on_state_update(task_id, state)
            if self._persist_enabled:
                self._persistence.save_task_state(task_id, state.model_dump())

            # Illustrative simple chained delegation: if 'risk' keyword not present and contract agent used, call risk agent second
            if agent_name == 'contract_review' and 'risk' not in query:
                risk_agent = self.agent_manager.get_agent('risk_analysis')
                if risk_agent:
                    secondary = risk_agent.process_input(input_data, conversation_id)
                    state.history.append({"risk_analysis": secondary})
                    if self._on_state_update:
                        self._on_state_update(task_id, state)
                    if self._persist_enabled:
                        self._persistence.save_task_state(task_id, state.model_dump())
                    merged = {**primary_result, **secondary}
                else:
                    merged = primary_result
            else:
                merged = primary_result
            state.status = 'completed'
            if self._on_state_update:
                self._on_state_update(task_id, state)
            if self._persist_enabled:
                self._persistence.save_task_state(task_id, state.model_dump())
            self._metrics["completed"] += 1
            return AgentResponse(task_id=task_id, output_data=merged, status='completed')
        except Exception as e:
            state.status = 'failed'
            if self._on_state_update:
                self._on_state_update(task_id, state)
            if self._persist_enabled:
                self._persistence.save_task_state(task_id, state.model_dump())
            self._metrics["failed"] += 1
            return AgentResponse(task_id=task_id, output_data={}, status='failed', errors=[str(e)])

    def run_workflow_background(self, task_request: TaskRequest):
        def _worker():
            self.run_workflow_sync(task_request)
        thread = threading.Thread(target=_worker, daemon=True)
        thread.start()
        return {"task_id": task_request.task_id, "status": "running"}

    def get_task_status(self, task_id: str) -> AgentState:
        return self.states.get(task_id, AgentState(agent_id='', context={}, history=[], status='not_found'))

    def list_tasks(self) -> list[dict[str, Any]]:
        summaries = []
        source_states = self.states
        if self._persist_enabled and not self.states:
            raw = self._persistence.load_all_tasks()
            for tid, st_dict in raw.items():
                try:
                    source_states[tid] = AgentState(**st_dict)
                except Exception:
                    continue
        for tid, st in source_states.items():
            summaries.append({
                "task_id": tid,
                "agent_id": st.agent_id,
                "status": st.status,
                "history_length": len(st.history),
            })
        return summaries

    def get_metrics(self) -> Dict[str, int]:
        return dict(self._metrics)