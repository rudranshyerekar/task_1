"""
Application configuration — single source of truth for all settings.

Loads from .env file via Pydantic BaseSettings. Every module imports `settings`
from here instead of reading os.environ directly.
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """
    Central application settings loaded from environment variables / .env file.
    """

    # --- Database ---
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/ai_crm"

    # Sync URL for Alembic migrations (derived at runtime if not set)
    DATABASE_URL_SYNC: str = "mysql+pymysql://root:password@localhost:3306/ai_crm"

    # --- Groq LLM ---
    GROQ_API_KEY: str = ""
    GROQ_MODEL_NAME: str = "llama-3.3-70b-versatile"
    GROQ_FALLBACK_MODEL: str = "openai/gpt-oss-120b"

    # --- App ---
    SECRET_KEY: str = "change-this-to-a-random-secret"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # --- Demo Rep ID (no auth — hardcoded for this assignment) ---
    DEFAULT_REP_ID: str = "00000000-0000-0000-0000-000000000001"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    class Config:
        env_file = ("../.env", ".env")  # Check parent dir first (project root), then CWD
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra env vars not defined here


# Singleton — import this everywhere
settings = Settings()
