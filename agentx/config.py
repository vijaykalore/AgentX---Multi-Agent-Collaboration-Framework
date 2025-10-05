from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    app_name: str = Field(default="AgentX", env="APP_NAME")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    enable_stub_if_no_key: bool = Field(default=True, env="ENABLE_STUB_IF_NO_KEY")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    background_thread_pool_size: int = Field(default=4, env="BG_THREAD_POOL")
    websocket_broadcast_interval_ms: int = Field(default=500, env="WS_BROADCAST_MS")
    auto_demo_enabled: bool = Field(default=False, env="AUTO_DEMO_ENABLED")
    auto_demo_interval_seconds: int = Field(default=90, env="AUTO_DEMO_INTERVAL_SECONDS")
    auto_demo_batch_size: int = Field(default=1, env="AUTO_DEMO_BATCH_SIZE")
    structured_logging: bool = Field(default=False, env="STRUCTURED_LOGGING")
    enable_persistence: bool = Field(default=True, env="ENABLE_PERSISTENCE")
    persistence_path: str = Field(default="storage/agentx.db", env="PERSISTENCE_PATH")
    port: int = Field(default=8000, env="PORT")
    port_auto_increment: bool = Field(default=True, env="PORT_AUTO_INCREMENT")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
