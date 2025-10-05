import json, os, threading, time
from typing import Dict, Any

_lock = threading.Lock()

class JsonPersistence:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({"tasks": {}, "memory": {}}, f)

    def _read(self) -> Dict[str, Any]:
        with open(self.path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _write(self, data: Dict[str, Any]):
        tmp = self.path + ".tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    def save_task_state(self, task_id: str, state: Dict[str, Any]):
        with _lock:
            data = self._read()
            data['tasks'][task_id] = state
            self._write(data)

    def load_all_tasks(self) -> Dict[str, Any]:
        with _lock:
            return self._read().get('tasks', {})

    def append_memory(self, agent_id: str, record: Dict[str, Any]):
        with _lock:
            data = self._read()
            data['memory'].setdefault(agent_id, []).append(record)
            self._write(data)

    def load_memory(self, agent_id: str):
        with _lock:
            return self._read().get('memory', {}).get(agent_id, [])
