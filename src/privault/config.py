"""Central, immutable settings. Every tunable lives here, never hard-coded elsewhere."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Values come from environment variables or a git-ignored `.env` file."""

    model_config = SettingsConfigDict(env_file=".env", frozen=True, extra="ignore")

    # Local model runtime. Any OpenAI-compatible server works (Ollama today, maybe vLLM later).
    llm_base_url: str = "http://localhost:11434/v1"
    llm_model: str = "qwen2.5:7b"
    vision_model: str = "qwen2.5vl:7b"
    embed_model: str = "nomic-embed-text"

    # Local storage. Both paths live under the git-ignored data/ folder.
    db_path: str = "data/finance.db"
    chroma_path: str = "data/chroma"

    # Guardrails for LLM-written SQL.
    sql_max_attempts: int = Field(default=3, gt=0)
    sql_timeout_seconds: float = Field(default=5, gt=0)
    sql_max_rows: int = Field(default=1000, gt=0)
