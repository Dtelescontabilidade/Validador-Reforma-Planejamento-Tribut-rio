"""Configuração da aplicação. Todos os segredos vêm de variáveis de ambiente (nunca do código)."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_CHAVE_DEV = "dev-inseguro-somente-desenvolvimento-local-000000"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = Field(default="development", pattern="^(development|test|staging|production)$")
    database_url: str = "postgresql+psycopg://tributario:tributario@localhost:5432/tributario"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = _CHAVE_DEV
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]
    storage_dir: Path = Path("../storage")
    max_upload_mb: int = 512
    api_prefix: str = "/api/v1"

    # Fase 2 / Fase 9 — declaradas para documentação, sem uso nesta fase
    cnpj_provider: str = "dados_abertos"
    cnpj_provider_token: str | None = None
    ai_enabled: bool = False
    anthropic_api_key: str | None = None

    @model_validator(mode="after")
    def _exigir_segredo_fora_de_dev(self) -> "Settings":
        if self.environment in {"staging", "production"}:
            if self.secret_key == _CHAVE_DEV or len(self.secret_key) < 32:
                raise ValueError("SECRET_KEY obrigatória (>= 32 caracteres) em staging/produção")
        return self

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
