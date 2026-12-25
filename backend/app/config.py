from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    secret_key: str = "dev-ng-medexam-jwt-secret-key-2026"
    cors_origins: str = "http://localhost:3005,http://127.0.0.1:3005,https://nigerian-md.vercel.app"

    database_url: str = "postgresql+psycopg://medexam:medexam_password@localhost:5442/nigerian_medexam"

    # Fly Upstash Redis (optional)
    redis_url: str = ""

    # Fly Tigris S3-compatible object storage (optional)
    bucket_name: str = ""
    aws_endpoint_url_s3: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "auto"

    qdrant_mode: str = "remote"  # "remote" | "local"
    qdrant_url: str = "http://localhost:6343"
    qdrant_api_key: str = ""
    qdrant_local_path: str = "./qdrant_local_data"

    ai_provider: str = "auto"  # "auto" | "openai" | "gemini" | "local_rag"
    google_api_key: str = ""
    gemini_chat_model: str = "gemini-2.5-flash"
    gemini_embed_model: str = "text-embedding-004"

    openai_api_key: str = ""
    openai_sol_model: str = "gpt-6.2-sol-healthcare"
    openai_luna_model: str = "gpt-6-luna-healthcare"
    openai_chat_model: str = "gpt-6-luna-healthcare"
    openai_embed_model: str = "text-embedding-3-small"
    openai_realtime_model: str = "gpt-realtime-2.1-mini"

    # GetStream Video / Voice OSCE Live Call credentials
    stream_api_key: str = ""
    stream_api_secret: str = ""

    dense_vector_dim: int = 768

    @property
    def sqlalchemy_database_url(self) -> str:
        url = (self.database_url or "").strip()
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url[len("postgres://") :]
        if url.startswith("postgresql://") and "+psycopg" not in url:
            return "postgresql+psycopg://" + url[len("postgresql://") :]
        return url

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_ai_provider(self) -> str:
        if self.ai_provider in ("gemini", "openai", "local_rag"):
            return self.ai_provider
        if self.openai_api_key:
            return "openai"
        if self.google_api_key:
            return "gemini"
        return "local_rag"


@lru_cache
def get_settings() -> Settings:
    return Settings()
