from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pydantic import field_validator, model_validator


class Settings(BaseSettings):
    # Project Metadata
    project_name: str = "IDP Engine"
    project_version: str = "1.0.0"

    # File System
    temp_dir: str = "temp_files"

    # API Keys & Endpoints (automatically read from .env)
    gemini_api_key: Optional[str] = None
    qdrant_url: str = ""
    qdrant_api_key: Optional[str] = None

    # Environment Configuration
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("qdrant_url")
    @classmethod
    def check_required(cls, v: str, info) -> str:
        if not v:
            raise ValueError(
                f"{info.field_name} is required. Set it in your .env file."
            )
        return v

    @model_validator(mode="after")
    @classmethod
    def validate_api_key(cls, values):
        if not values.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY is required. Set it in your .env file."
            )
        return values


settings = Settings()
