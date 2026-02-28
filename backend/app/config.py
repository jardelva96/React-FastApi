# ============================================================
# APP CONFIGURATION
# ============================================================

from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database (default to local SQLite for easy setup)
    database_url: str = "sqlite:///./data.db"

    # JWT
    secret_key: str = "chave-padrao-troque-no-env"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    # Environment
    environment: str = "development"
    port: int = 8000
    app_name: str = "API Gestao de Produtos"
    app_version: str = "1.1.0"

    # CORS origins can be set as comma-separated string in .env
    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Convenience for local development
    auto_create_tables: bool = True

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
