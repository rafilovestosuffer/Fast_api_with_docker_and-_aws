"""
Central configuration — all settings are read from environment variables.
Override defaults by creating a .env file in the project root.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    # ── App ───────────────────────────────────────────────────────────────────
    APP_NAME: str = "Insurance Premium Prediction API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ── Server ────────────────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1

    # ── Security ──────────────────────────────────────────────────────────────
    API_KEY: str = "changeme-secret-key"
    API_KEY_HEADER: str = "X-API-Key"

    # ── Rate limiting ─────────────────────────────────────────────────────────
    RATE_LIMIT: str = "60/minute"

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_JSON: bool = False          # set True in production for structured JSON logs

    # ── MLflow ────────────────────────────────────────────────────────────────
    MLFLOW_TRACKING_URI: str = "mlruns"
    MLFLOW_EXPERIMENT_NAME: str = "insurance-premium-prediction"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
