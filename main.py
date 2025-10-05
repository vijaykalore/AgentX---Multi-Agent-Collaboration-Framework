import uvicorn, socket
from agentx.api.server import app
from agentx.config import get_settings


def find_available_port(start_port: int, max_tries: int = 10) -> int:
    settings = get_settings()
    port = start_port
    for i in range(max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("0.0.0.0", port))
                # success, release and return
                return port
            except OSError:
                if not settings.port_auto_increment:
                    break
                port += 1
    return start_port  # fallback


if __name__ == "__main__":
    settings = get_settings()
    target_port = find_available_port(settings.port)
    if target_port != settings.port:
        print(f"[AgentX] Port {settings.port} in use, switching to {target_port}")
    uvicorn.run(app, host="0.0.0.0", port=target_port)