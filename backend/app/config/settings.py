from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="Neuro Agent")
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")

    backend_host: str = Field(default="127.0.0.1")
    backend_port: int = Field(default=8000)
    frontend_host: str = Field(default="127.0.0.1")
    frontend_port: int = Field(default=8501)

    backend_cors_origins: str = Field(default="http://localhost:8501,http://127.0.0.1:8501")

    runtime_provider: str = Field(default="llama_cpp")
    llama_cpp_base_url: str = Field(default="http://127.0.0.1:8080")
    ollama_base_url: str = Field(default="http://127.0.0.1:11434")

    model_storage_dir: str = Field(default="models")
    default_model_profile: str = Field(default="qwen3-4b-q4km")
    active_model_profile: str = Field(default="qwen3-4b-q4km")

    default_max_tokens: int = Field(default=512)
    default_temperature: float = Field(default=0.7)
    default_top_p: float = Field(default=0.9)
    default_n_ctx: int = Field(default=2048)
    request_timeout_seconds: int = Field(default=120)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
