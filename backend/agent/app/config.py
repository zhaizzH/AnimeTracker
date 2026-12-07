from dataclasses import dataclass
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="forbid")

    dashscope_api_key: str = ""

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-v4-flash"
    deepseek_model_route: str = "deepseek-v4-flash"

    llm_provider: str = ""
    llm_reasoning_effort: str = "high"

    llm_temperature: float = 0.3
    llm_max_tokens: int = 4096

    agent_history_max_messages: int = Field(default=40, gt=0)
    agent_history_max_chars: int = Field(default=12000, ge=4096)
    agent_tool_call_limit: int = Field(default=12, gt=0)
    agent_model_call_limit: int = Field(default=8, gt=0)
    agent_recursion_limit: int = Field(default=60, gt=0)

    agent_host: str = "0.0.0.0"
    agent_port: int = 8090

    backend_base_url: str = "http://localhost:8080"

    jwt_secret: str = "dev-secret-key-not-for-production-use-change-it"

    redis_url: str = "redis://localhost:6379/0"
    rag_redis_url: str = ""
    rag_index_version: str = "v1"
    rag_embedding_model: Literal["text-embedding-v4"] = "text-embedding-v4"
    rag_embedding_dim: Literal[1024] = 1024
    rag_enabled: bool = False

    cors_origins: list[str] = ["http://localhost:5173"]

    animetracker_log: str = ""
    bangumi_base_url: str = "https://api.bgm.tv"
    bangumi_image_proxy_url: str = ""
    bangumi_access_token: str = ""
    bangumi_user_agent: str = "zhaizzH/AnimeTracker"
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "anime_tracker"
    minio_endpoint: str = "localhost:9000"
    minio_public_base_url: str = ""
    minio_secure: bool = False
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "anime-tracker"
    minio_raw_bucket: str = "anime-tracker-private"

    rag_profile_version: str = "subject-profile-v1"
    search_index_lease_seconds: str = "300"
    backfill_batch_size: str = "50"
    backfill_max_batches: str = "10"
    rag_trusted_tag_min_count: str = "100"
    business_base_url: str = "http://127.0.0.1:8080"

    @field_validator("rag_embedding_dim", mode="before")
    @classmethod
    def _accept_dotenv_embedding_dim(cls, value: object) -> object:
        if isinstance(value, str) and value.strip().isdigit():
            return int(value)
        return value

    @model_validator(mode="after")
    def raw_bucket_must_be_private(self) -> "Settings":
        if self.minio_raw_bucket == self.minio_bucket:
            raise ValueError("MINIO_RAW_BUCKET 必须与 MINIO_BUCKET 不同")
        return self

    @property
    def effective_rag_redis_url(self) -> str:
        return self.rag_redis_url or self.redis_url

settings = Settings()

@dataclass(frozen=True)
class ResolvedLlmProviderConfig:
    provider: Literal["deepseek"]
    api_key: SecretStr
    model: str
    route_model: str
    reasoning_effort: str = "high"
    base_url: str | None = None

def _resolve_by_key(s: Settings) -> ResolvedLlmProviderConfig:
    if s.deepseek_api_key:
        return ResolvedLlmProviderConfig(
            provider="deepseek", api_key=SecretStr(s.deepseek_api_key),
            model=s.deepseek_model, route_model=s.deepseek_model_route,
            reasoning_effort=s.llm_reasoning_effort, base_url=s.deepseek_base_url,
        )
    raise ValueError("LLM API Key 未配置: 请设置 DEEPSEEK_API_KEY，或设置 LLM_PROVIDER=deepseek")

def resolve_llm_provider(s: Settings) -> ResolvedLlmProviderConfig:
    provider = s.llm_provider.strip()
    if provider:
        if provider != "deepseek":
            raise ValueError(
                f"无效的 LLM_PROVIDER={s.llm_provider!r}；仅支持 deepseek"
                "（百炼对话模型已移除，DASHSCOPE_API_KEY 现仅用于 RAG 嵌入）"
            )
        if not s.deepseek_api_key:
            raise ValueError("LLM_PROVIDER=deepseek 但未配置 DEEPSEEK_API_KEY")
        return ResolvedLlmProviderConfig(
            provider="deepseek", api_key=SecretStr(s.deepseek_api_key),
            model=s.deepseek_model, route_model=s.deepseek_model_route,
            reasoning_effort=s.llm_reasoning_effort, base_url=s.deepseek_base_url,
        )
    import logging
    logging.getLogger("app.config").warning(
        "LLM_PROVIDER 未配置，回退按 API Key 选择供应商；建议在 .env 显式设置 LLM_PROVIDER=deepseek")
    return _resolve_by_key(s)
