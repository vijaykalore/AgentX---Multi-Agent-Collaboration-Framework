from typing import Dict, Any, List
from agentx.models.models import MemoryRecord
import datetime
from agentx.config import get_settings
from agentx.utils.persistence import JsonPersistence

class MemoryStore:
    def __init__(self):
        self.store: Dict[str, List[MemoryRecord]] = {}
        settings = get_settings()
        self._persist_enabled = settings.enable_persistence
        self._persistence = JsonPersistence(settings.persistence_path) if self._persist_enabled else None

    def save_context(self, agent_id: str, conversation_id: str, data: Dict[str, Any]):
        record = MemoryRecord(
            agent_id=agent_id,
            conversation_id=conversation_id,
            data=data,
            timestamp=datetime.datetime.now()
        )
        if agent_id not in self.store:
            self.store[agent_id] = []
        self.store[agent_id].append(record)
        if self._persist_enabled:
            # append raw dict to persistence memory section
            self._persistence.append_memory(agent_id, {
                "conversation_id": conversation_id,
                "data": data,
                "timestamp": record.timestamp.isoformat()
            })

    def load_context(self, agent_id: str, conversation_id: str) -> List[Dict[str, Any]]:
        if agent_id in self.store:
            records = [r for r in self.store[agent_id] if r.conversation_id == conversation_id]
            return [r.data for r in records]
        if self._persist_enabled:
            # lazy hydrate memory entries for this agent
            persisted = self._persistence.load_memory(agent_id)
            hydrated: List[MemoryRecord] = []
            for m in persisted:
                try:
                    hydrated.append(MemoryRecord(
                        agent_id=agent_id,
                        conversation_id=m.get("conversation_id",""),
                        data=m.get("data", {}),
                        timestamp=datetime.datetime.fromisoformat(m.get("timestamp")) if m.get("timestamp") else datetime.datetime.now()
                    ))
                except Exception:
                    continue
            self.store[agent_id] = hydrated
            return [r.data for r in self.store[agent_id] if r.conversation_id == conversation_id]
        return []

    def get_all_context(self, agent_id: str) -> List[Dict[str, Any]]:
        if agent_id in self.store:
            return [r.data for r in self.store[agent_id]]
        if self._persist_enabled:
            _ = self.load_context(agent_id, "")  # hydrate
            return [r.data for r in self.store.get(agent_id, [])]
        return []