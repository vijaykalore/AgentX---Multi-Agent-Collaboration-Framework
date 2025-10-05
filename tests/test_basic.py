import json
from fastapi.testclient import TestClient
from agentx.api.server import app

client = TestClient(app)

def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    body = r.json()
    assert 'agents' in body

def test_sync_task():
    payload = {"task_id": "t_sync", "input_data": {"query": "Simple contract check"}, "metadata": {}}
    r = client.post('/tasks', json=payload)
    assert r.status_code == 200
    res = r.json()
    assert res['status'] in ('completed', 'failed')