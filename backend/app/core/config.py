from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost/traffic_os_ai"

    # LLM
    claude_api_key: str
    gemini_api_key: str
    claude_model: str = "claude-3-sonnet-20240229"

    # Search
    tavily_api_key: str
    google_api_key: Optional[str] = None
    google_search_engine_id: Optional[str] = None

    # App
    debug: bool = False
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
