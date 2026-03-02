"""Application configuration loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # project root


class Settings(BaseSettings):
    app_name: str = "Contract Analytics & Benchmarking Engine"
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'contract_analytics.db'}"
    uploads_dir: Path = BASE_DIR / "data" / "uploads"
    sample_dir: Path = BASE_DIR / "data" / "sample"
    anthropic_api_key: str = ""
    max_file_size_mb: int = 50
    claude_model: str = "claude-sonnet-4-20250514"

    model_config = {"env_prefix": "CONTRACT_ANALYTICS_", "env_file": ".env"}


settings = Settings()
