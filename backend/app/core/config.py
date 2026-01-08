from __future__ import annotations

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Contextual News Data Retrieval System"
    environment: str = "development"
    api_key: str = Field("", alias="API_KEY")
    database_url: str = Field(
        "postgresql+asyncpg://news:news@localhost:5432/news", alias="DATABASE_URL"
    )
    redis_url: str | None = Field("redis://localhost:6379/0", alias="REDIS_URL")
    cors_origins: list[AnyHttpUrl] | list[str] = Field(default_factory=list, alias="CORS_ORIGINS")
    enable_llm: bool = Field(False, alias="ENABLE_LLM")
    otlp_endpoint: str | None = Field(None, alias="OTLP_ENDPOINT")
    rate_limit_per_minute: int = Field(120, alias="RATE_LIMIT_PER_MINUTE")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


settings = Settings()
