import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # LLM Settings
    LLM_PROVIDER: str = "groq"
    GEMINI_MODEL: str = "gemini-3.7-flash"
    GOOGLE_API_KEY: str = ""
    LLM_MODEL: str = "openai/gpt-oss-120b"
    LLM_TEMPERATURE: float = 0.0
    OPENAI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # Version Tracking
    MODEL_VERSION: str = "groq-gpt-oss-120b-v1"
    SYSTEM_PROMPT_VERSION: str = "sp-agent-v1.0"
    TOOL_SCHEMA_VERSION: str = "v1.0"
    RETRIEVER_VERSION: str = "v1.0"

    # RAG Settings
    RAG_MIN_SCORE: float = 0.55
    RAG_SCORE_TYPE: str = "similarity"
    CHROMA_PERSIST_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "chromadb")

    # Execution Bounds
    MAX_AGENT_ITERATIONS: int = 5
    MAX_TOOL_CALLS_PER_REQUEST: int = 4
    REQUEST_TIMEOUT_SECONDS: int = 15

    # Service Connections
    SMARTPARK_BACKEND_URL: str = "http://localhost:8080"
    REDIS_URL: str = "redis://localhost:6379/1"

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    def is_llm_configured(self) -> bool:
        """Returns True if the active provider has a valid API key configured."""
        provider = self.LLM_PROVIDER.lower()
        if provider in ("groq", "qroq"):
            return bool(self.GROQ_API_KEY and not self.GROQ_API_KEY.startswith("dummy"))
        elif provider == "gemini":
            return bool(self.GOOGLE_API_KEY and not self.GOOGLE_API_KEY.startswith("dummy"))
        elif provider == "openai":
            return bool(self.OPENAI_API_KEY and not self.OPENAI_API_KEY.startswith("dummy"))
        return False

    def get_active_model_name(self) -> str:
        """Returns the model name for the active provider."""
        provider = self.LLM_PROVIDER.lower()
        if provider in ("groq", "qroq"):
            return self.GROQ_MODEL
        elif provider == "gemini":
            return self.GEMINI_MODEL
        return self.LLM_MODEL

settings = Settings()

