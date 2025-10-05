from abc import ABC, abstractmethod
from typing import Dict, Any
from agentx.memory.memory_store import MemoryStore
import os

try:
    from langchain_openai import ChatOpenAI  # type: ignore
except Exception:  # pragma: no cover - defensive, in case dependency missing at runtime
    ChatOpenAI = None  # fallback later


class _DummyResult:
    def __init__(self, content: str):
        self.content = content


class DummyChatModel:
    """Very small local stub so project still runs without a real API key."""
    def __init__(self, model_name: str = "stub-model"):
        self.model_name = model_name

    def invoke(self, prompt: str):  # mimic LangChain interface used
        safe = (prompt or "").replace("\n", " ")
        truncated = (safe[:400] + "...") if len(safe) > 400 else safe
        return _DummyResult(f"[Stub:{self.model_name}] {truncated}")

class LegalAgent(ABC):
    def __init__(self, agent_id: str, memory_store: MemoryStore, openai_api_key: str | None):
        self.agent_id = agent_id
        self.memory_store = memory_store
        key = (openai_api_key or "").strip()
        use_dummy = (not key) or ChatOpenAI is None
        if use_dummy:
            self.llm = DummyChatModel()
        else:
            try:
                # Newer API signature may differ; keep minimal args for compatibility
                self.llm = ChatOpenAI(temperature=0.3, api_key=key)  # type: ignore
            except Exception:
                # Fallback silently to dummy to avoid crashing the app
                self.llm = DummyChatModel()

    @abstractmethod
    def process_input(self, input_data: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        pass

    def get_memory(self, conversation_id: str) -> str:
        context = self.memory_store.load_context(self.agent_id, conversation_id)
        return "\n".join([str(c) for c in context])

    def save_memory(self, conversation_id: str, data: Dict[str, Any]):
        self.memory_store.save_context(self.agent_id, conversation_id, data)