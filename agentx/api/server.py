from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import logging, json, threading, time, random
from agentx.models.models import TaskRequest, AgentResponse
from agentx.orchestrator.orchestrator import AgentOrchestrator
from agentx.agents.agent_manager import AgentManager
from agentx.memory.memory_store import MemoryStore
from agentx.utils.ws_manager import ws_manager
from agentx.utils.persistence import JsonPersistence
from fastapi import WebSocket
from agentx.config import get_settings
import os
from dotenv import load_dotenv

load_dotenv()
openai_api_key = os.getenv('OPENAI_API_KEY')
if not openai_api_key:
    # Non-fatal: we fall back to local dummy model in base_agent
    print("[AgentX] WARNING: OPENAI_API_KEY not set – using stub model outputs.")

settings = get_settings()
memory_store = MemoryStore()
agent_manager = AgentManager(memory_store, openai_api_key)

def _state_callback(task_id, state):
    # Schedule async broadcast without blocking (convert AgentState to dict)
    import asyncio
    loop = asyncio.get_event_loop()
    payload = {"event": "state_update", "task_id": task_id, "state": state.model_dump()}
    if loop.is_running():
        loop.create_task(ws_manager.broadcast_json(payload))

orchestrator = AgentOrchestrator(agent_manager, on_state_update=_state_callback)
persistence = JsonPersistence(get_settings().persistence_path) if get_settings().enable_persistence else None

app = FastAPI(title="AgentX API", description="Multi-Agent Collaboration Framework for Legal Tasks")

# Basic CORS (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.structured_logging:
    class JsonFormatter(logging.Formatter):
        def format(self, record):
            base = {
                "ts": self.formatTime(record, datefmt='%Y-%m-%dT%H:%M:%S'),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
            }
            return json.dumps(base, ensure_ascii=False)
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), handlers=[handler])
else:
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format='[%(asctime)s] %(levelname)s %(message)s')
logger = logging.getLogger("agentx")

def _auto_demo_loop():
    while True:
        if settings.auto_demo_enabled:
            try:
                for i in range(settings.auto_demo_batch_size):
                    tid = f"auto_{int(time.time())}_{random.randint(100,999)}"
                    q = random.choice([
                        "Review contract termination clause",
                        "Assess risk exposure in indemnity language",
                        "Summarize case law relevance",
                        "Identify liability limitations",
                    ])
                    task = TaskRequest(task_id=tid, input_data={"query": q}, metadata={"auto": True})
                    orchestrator.run_workflow_background(task)
                logger.info("Auto-demo batch submitted")
            except Exception as e:
                logger.error("Auto-demo error: %s", e)
        time.sleep(max(5, settings.auto_demo_interval_seconds))

demo_thread = threading.Thread(target=_auto_demo_loop, daemon=True)
demo_thread.start()

@app.get("/", response_class=HTMLResponse)
async def root():
        return """
        <html>
            <head>
                <title>AgentX</title>
                        <style>
                    body { font-family: system-ui, Arial, sans-serif; margin: 40px; color:#222; }
                            h1 { margin-top:0; font-size: 1.9rem; }
                    form { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:1rem; }
                    input[type=text]{ flex:1; padding:8px; border:1px solid #999; border-radius:4px; }
                    button { padding:8px 16px; background:#222; color:#fff; border:none; border-radius:4px; cursor:pointer; }
                    button:hover { background:#444; }
                            .log { white-space:pre-wrap; background:#f8f9fa; padding:12px; border:1px solid #ddd; border-radius:6px; font-size: 13px; line-height:1.4; }
                            .pill { display:inline-block; padding:2px 8px; background:#222; color:#fff; border-radius:20px; font-size:11px; margin-right:6px; }
                            .task-item { border-bottom:1px solid #eee; padding:4px 0; }
                            .grid { display:grid; grid-template-columns:1fr 1fr; gap:24px; }
                            @media (max-width: 900px){ .grid { grid-template-columns:1fr; } }
                    footer { margin-top:2rem; font-size:12px; color:#666; }
                </style>
                <script>
                            let ws;
                                async function submitTask(e){
                        e.preventDefault();
                        const q = document.getElementById('query').value;
                        const id = 'task_' + Date.now();
                        const payload = {task_id:id, input_data:{query:q}, metadata:{}};
                        const res = await fetch('/tasks?mode=background', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
                        const data = await res.json();
                        document.getElementById('status').textContent = 'Submitted: ' + JSON.stringify(data, null, 2);
                                ensureWS();
                                loadTasks();
                    }
                                async function loadTasks(){
                                    const r = await fetch('/tasks');
                                    const j = await r.json();
                                    document.getElementById('tasks').textContent = JSON.stringify(j, null, 2);
                                }
                            function ensureWS(){
                                if(ws && ws.readyState === WebSocket.OPEN) return;
                                ws = new WebSocket((location.protocol==='https:'?'wss://':'ws://') + location.host + '/ws');
                                ws.onmessage = ev => {
                                    try {
                                        const data = JSON.parse(ev.data);
                                        if(data.event === 'state_update'){
                                            document.getElementById('result').textContent = JSON.stringify(data.state, null, 2);
                                            loadTasks();
                                        }
                                    } catch(e){ console.error('WS parse error', e); }
                                };
                                ws.onopen = ()=> console.log('WS connected');
                                ws.onclose = ()=> console.log('WS closed');
                            }
                            window.addEventListener('load', ()=>{ ensureWS(); loadTasks(); });
                </script>
            </head>
            <body>
                <h1>AgentX</h1>
            <p>Submit a legal query. The system routes to specialized agents and may chain analyses. If no real API key is configured, a local stub model will respond.</p>
                <form onsubmit="submitTask(event)">
                    <input id="query" type="text" placeholder="e.g. Review this SaaS contract for indemnity risks" required />
                    <button type="submit">Run</button>
                </form>
                        <div class="grid">
                            <div>
                                <h3>Status</h3>
                                <pre id="status" class="log"></pre>
                                <h3>Live Result</h3>
                                <pre id="result" class="log"></pre>
                            </div>
                            <div>
                                <h3>All Tasks <button style="float:right" onclick="loadTasks()">Refresh</button></h3>
                                <pre id="tasks" class="log"></pre>
                            </div>
                        </div>
                <p><a href="/docs" target="_blank">Interactive API Docs</a></p>
                <footer>AgentX prototype – local development UI</footer>
            </body>
        </html>
        """

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )

@app.post("/tasks")
async def submit_task(task: TaskRequest, mode: str = "sync"):
    try:
        logger.info(f"Task received: id=%s mode=%s", task.task_id, mode)
        if mode == "background":
            return orchestrator.run_workflow_background(task)
        return orchestrator.run_workflow_sync(task)
    except Exception as e:
        logger.exception("Task processing failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "openai_key": bool(openai_api_key), "agents": list(agent_manager.agents.keys())}

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws_manager.connect(ws)
    try:
        while True:
            # Keep alive; ignore client messages
            await ws.receive_text()
    except Exception:
        pass
    finally:
        await ws_manager.disconnect(ws)

@app.get("/metrics")
async def metrics():
    return orchestrator.get_metrics()

@app.post("/demo/seed")
async def seed_demo(n: int = 3):
    """Create N demo tasks automatically for UI showcasing."""
    for i in range(n):
        tid = f"demo_auto_{i}"
        task = TaskRequest(task_id=tid, input_data={"query": f"Review draft # {i} contract terms"}, metadata={})
        orchestrator.run_workflow_background(task)
    return {"created": n}

@app.post("/demo/toggle")
async def toggle_demo(enable: bool):
    settings.auto_demo_enabled = enable
    return {"auto_demo_enabled": settings.auto_demo_enabled}

@app.post("/logging/level")
async def set_log_level(level: str):
    level_upper = level.upper()
    if level_upper not in ("DEBUG","INFO","WARNING","ERROR","CRITICAL"):
        raise HTTPException(status_code=400, detail="Invalid level")
    logging.getLogger().setLevel(level_upper)
    return {"level": level_upper}

@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    state = orchestrator.get_task_status(task_id)
    if state.status == 'not_found':
        raise HTTPException(status_code=404, detail="Task not found")
    return state

@app.get("/tasks/{task_id}/export")
async def export_task(task_id: str, include_history: bool = True):
    state = orchestrator.get_task_status(task_id)
    if state.status == 'not_found':
        raise HTTPException(status_code=404, detail="Task not found")
    data = state.model_dump()
    if not include_history:
        data['history'] = []
    return data

@app.get("/tasks")
async def list_tasks():
    return orchestrator.list_tasks()

@app.get("/agents")
async def list_agents():
    return list(agent_manager.agents.keys())

@app.post("/agents")
async def register_agent(name: str, agent_class: str):
    # For simplicity, assume agent_class is the class name, but not implemented fully
    # In real, would load dynamically
    return {"message": "Not implemented"}

@app.get("/logs/{task_id}")
async def get_logs(task_id: str):
    # Simple, return state history
    state = orchestrator.get_task_status(task_id)
    return state.history

@app.get("/search")
async def search(q: str, limit: int = 10):
    if not q:
        return []
    results = []
    # search tasks
    try:
        tasks = persistence.load_all_tasks() if persistence else {}
        for tid, st in tasks.items():
            text_blob = str(st)
            if q.lower() in text_blob.lower():
                results.append({"type": "task", "task_id": tid})
                if len(results) >= limit:
                    return results
    except Exception:
        pass
    # search memory
    try:
        if persistence:
            mem = persistence._read().get('memory', {})  # internal read OK for search
            for agent_id, records in mem.items():
                for r in records:
                    if q.lower() in str(r).lower():
                        results.append({"type": "memory", "agent_id": agent_id, "conversation_id": r.get('conversation_id','')})
                        if len(results) >= limit:
                            return results
    except Exception:
        pass
    return results