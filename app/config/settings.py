"""Centralized, environment-driven configuration.

Every other module should read configuration through `get_settings()` rather
than reaching for `os.environ` directly. This keeps configuration in one
place and makes it trivial to override values in tests.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Database ---------------------------------------------------------
    database_url: str = "postgresql+psycopg://soccer:soccer@localhost:5432/soccer"

    # --- LLM ----------------------------------------------------------------
    # `ollama_*` settings only configure the *default* provider. Application
    # code should depend on the `LLMClient` protocol in app.llm, not on
    # these fields, so a different provider can be swapped in later.
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b-instruct-q4_K_M"
    ollama_request_timeout_seconds: float = 60.0

    # --- App ------------------------------------------------------------------
    app_env: str = "local"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    Cached so we parse the environment once per process; tests can bypass
    this by constructing `Settings(...)` directly.
    """
    return Settings()
