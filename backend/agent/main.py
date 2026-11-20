import logging
from array import array
from contextlib import asynccontextmanager
import math
from typing import Any, Callable

from dotenv import load_dotenv
from fastapi import FastAPI
import redis

load_dotenv()
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat as chat_api
from app.api import admin_config as admin_config_api
from app.api import import_api as import_api_api
from app.admin.config_service import AdminConfigService
from app.adapters.business_http import HttpBusinessGateway
from app.adapters.llm.agent_factory import AgentLlmFactory
from app.adapters.llm.embeddings import DashScopeEmbeddingClient
from app.adapters.redis import RedisChatStore
from app.adapters.redis.run_state import RedisRunStateStore
from app.adapters.redis.model_config_repository import RedisModelConfigRepository
from app.adapters.redis.prompt_repository import RedisPromptRepository
from app.adapters.redis.subject_index import RedisSubjectIndex
from app.adapters.redis.user_preference import RedisUserPreferenceProvider
from app.api.admin_config import require_admin
from app.api.deps import verify_token
from app.admin.import_service import ImportService
from app.agent.dependencies import AgentDependencies
from app.agent.graph import build_graph
from app.adapters.subprocess.import_job import SubprocessImportJobLauncher
from app.config import resolve_llm_provider, settings
from app.agent.ports import AgentRuntimeBudget, BusinessApi
from app.rag.retrieval import AuthorityLookup, RagRetrievalService
from app.rag.schemas import RetrievalQuery
from app.rag.use_case import RetrieveSubjectsUseCase
from app.shared.observability import configure_logging, trace_context_middleware
from app.chat.runs import ChatRunManager
from app.chat.service import ChatService

configure_logging()
logger = logging.getLogger(__name__)
_MAX_CANDIDATES = 15
_VECTOR_BYTES = 1024 * 4


class _UnavailableIndex:
    @staticmethod
    def lexical_search(*_args: Any, **_kwargs: Any) -> None:
        raise RuntimeError("RAG 索引未启用")

    @staticmethod
    def semantic_search(*_args: Any, **_kwargs: Any) -> None:
        raise RuntimeError("RAG 索引未启用")


class _UnavailableEmbeddings:
    @staticmethod
    def embed_documents(*_args: Any, **_kwargs: Any) -> list[list[float]]:
        raise RuntimeError("RAG 向量服务未启用")


class _NoPreferenceProvider:
    @staticmethod
    def load(_user_id: int, _token: str | None):
        return None, False


def _business_search_builders() -> tuple[
    dict[str, Callable[[BusinessApi], AuthorityLookup]],
    Callable[[BusinessApi], AuthorityLookup],
]:
    """按 mode 返回构造器：给一个已绑定凭据的 api，得到无 token 参数的检索函数。

    绑定发生在请求边界（``BusinessGateway.for_user``），
    检索层拿到的是已带凭据的调用面。
    """

    def search(api):
        def run(query: RetrievalQuery) -> dict | list:
            text = query.semantic_query or " ".join(query.keywords)
            return api.search_subjects(text, size=_MAX_CANDIDATES)

        return run

    def discover(api):
        def run(query: RetrievalQuery) -> dict | list:
            if query.year_from == query.year_to and query.year_from and query.quarter:
                return api.request(
                    "GET",
                    "/api/client/subjects/season",
                    params={"year": query.year_from, "quarter": query.quarter, "page": 1, "size": _MAX_CANDIDATES},
                )
            return api.request(
                "GET",
                "/api/client/subjects",
                params={"sort": "collectionTotal", "order": "desc", "page": 1, "size": _MAX_CANDIDATES},
            )

        return run

    def recommend(api):
        def run(_query: RetrievalQuery) -> dict | list:
            return api.request(
                "GET",
                "/api/client/subjects",
                params={"sort": "collectionTotal", "order": "desc", "page": 1, "size": _MAX_CANDIDATES},
            )

        return run

    def lexical(api):
        def run(query: RetrievalQuery) -> dict | list:
            """由业务侧提供的带版本 MySQL FULLTEXT 契约。

            该接口刻意与旧版 subject 搜索分离：
            它必须从同一个活动发布中返回 ``indexVersion`` 与 ``items``。
            在业务侧提供之前，适配器返回显式错误，
            检索服务回退到旧版权威搜索。
            """
            text = query.semantic_query or " ".join(query.keywords)
            payload = {
                "q": text,
                "tags": list(query.meta_tags),
                "scoreMin": query.score_min,
                "scoreMax": None,
                "year": query.year_from if query.year_from == query.year_to else None,
                "weekday": None,
                # 排除项由类型化 Agent 查询路径实现；它们不是业务白名单，
                # 绝不能作为 subjectIds 发送。
                "subjectIds": None,
                "limit": _MAX_CANDIDATES,
            }
            return api.lexical_search(payload)

        return run

    modes = {"search": search, "discover": discover, "recommend": recommend}
    return modes, lexical


def _build_agent_dependencies(model_configs, prompts, import_service) -> AgentDependencies:
    business = HttpBusinessGateway(settings.backend_base_url)
    search_builders, lexical_builder = _business_search_builders()
    if settings.rag_enabled:
        rag_redis = redis.Redis.from_url(settings.effective_rag_redis_url)
        index = RedisSubjectIndex(rag_redis)
        embeddings = DashScopeEmbeddingClient(settings.dashscope_api_key)
        preference_provider = RedisUserPreferenceProvider(
            rag_redis,
            business=business,
            vector_lookup=_subject_vector_lookup(
                rag_redis, _resolve_active_index_version(settings),
            ),
        )
    else:
        index = _UnavailableIndex()
        embeddings = _UnavailableEmbeddings()
        preference_provider = _NoPreferenceProvider()
    retrieval = RagRetrievalService(index, embeddings)
    return AgentDependencies(
        business=business,
        retrieval=RetrieveSubjectsUseCase(
            retrieval=retrieval,
            preference_provider=preference_provider,
            business=business,
            business_search_builders=search_builders,
            lexical_builder=lexical_builder,
        ),
        llm_factory=AgentLlmFactory(settings, model_configs),
        prompt_repository=prompts,
        import_service=import_service,
        runtime_budget=AgentRuntimeBudget(
            tool_call_limit=settings.agent_tool_call_limit,
            model_call_limit=settings.agent_model_call_limit,
            recursion_limit=settings.agent_recursion_limit,
        ),
    )


def _is_valid_index_version(version: Any) -> bool:
    """与 MySqlReleaseStore.activate() 同族约束：版本串会直接拼进 Redis key。"""
    return (
        isinstance(version, str)
        and bool(version)
        and ":" not in version
        and not any(char.isspace() for char in version)
    )


def _resolve_active_index_version(settings_obj=settings, *, store_factory=None) -> str | None:
    """读取 MySQL `search_index_release` 的 ACTIVE 版本。

    fail-safe：MySQL 不可达、无 ACTIVE release、版本非法都只返回 None 并告警，
    绝不中断 lifespan 或请求。禁止回退到 `RAG_INDEX_VERSION` 猜测在线版本
    （spec `rag-retrieval-contract.md`），故此处没有任何配置兜底。
    """
    try:
        if store_factory is None:
            from sqlalchemy.orm import Session

            from app.adapters.mysql.import_records import get_engine
            from app.adapters.mysql.release_store import MySqlReleaseStore

            engine = get_engine(
                settings_obj.db_host,
                settings_obj.db_port,
                settings_obj.db_user,
                settings_obj.db_password,
                settings_obj.db_name,
            )
            store_factory = lambda: MySqlReleaseStore(lambda: Session(engine))  # noqa: E731
        version = store_factory().active_version()
    except Exception as exc:
        logger.warning("RAG active release 版本解析失败，个性化降级: %s", repr(exc))
        return None
    if not _is_valid_index_version(version):
        logger.warning("RAG active release 版本非法: %r，个性化降级", version)
        return None
    return version


def _subject_vector_lookup(rag_redis, index_version: str | None = None):
    def lookup(subject_id: int):
        # 版本缺失即无权威版本可用，不得用配置版本猜测；个性化静默降级由
        # _resolve_active_index_version 的告警日志区分于「用户本就无收藏」。
        if not _is_valid_index_version(index_version):
            return None
        try:
            raw = rag_redis.execute_command(
                "VEMB",
                f"rag:vectors:SUBJECT:{index_version}",
                f"SUBJECT:{int(subject_id)}",
                "RAW",
            )
        except Exception:
            return None
        if not isinstance(raw, bytes) or len(raw) != _VECTOR_BYTES:
            return None
        vector = array("f")
        vector.frombytes(raw)
        return list(vector) if all(math.isfinite(value) for value in vector) else None

    return lookup


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动即校验 LLM 配置；只记录供应商与模型名，绝不记录密钥
    resolved = resolve_llm_provider(settings)
    logger.info("LLM 供应商: %s, 模型: %s, 路由模型: %s", resolved.provider, resolved.model, resolved.route_model)

    logger.info("初始化 Redis 存储...")
    store = RedisChatStore(settings.redis_url)
    try:
        await store.init_db()
    except Exception as exc:
        logger.warning("Redis 连接失败,启动继续(会话功能将不可用): %s", repr(exc))
    app.state.store = store
    app.state.settings = settings

    # health 依赖：另建轻量网关与（可选）RAG Redis 客户端。二者构造无 IO，
    # 不影响图组装；探测由 health 每次都真实发起。
    app.state.business_gateway = HttpBusinessGateway(settings.backend_base_url)
    app.state.rag_redis = (
        redis.Redis.from_url(settings.effective_rag_redis_url) if settings.rag_enabled else None
    )

    logger.info("初始化托管提示词快照...")
    model_configs = RedisModelConfigRepository(settings.redis_url)
    prompts = RedisPromptRepository(settings.redis_url)
    prompts.initialize_snapshot()
    app.state.admin_config_service = AdminConfigService(model_configs, prompts, settings)
    app.state.import_service = ImportService(SubprocessImportJobLauncher())

    logger.info("构建 client agent 图...")
    graph = build_graph(_build_agent_dependencies(model_configs, prompts, app.state.import_service))

    logger.info("创建聊天服务...")
    # D9：run 管理器持有独立生命周期；关闭时 cancel + 10s 超时。
    # 状态投影用独立 Redis 客户端：它的读写是「尽力而为」的，不应与聊天存储
    # 共享连接池的错误语义。
    run_state_redis = redis.asyncio.from_url(
        settings.redis_url, decode_responses=True, socket_connect_timeout=2
    )
    chat_runs = ChatRunManager(
        store=store, run_state_store=RedisRunStateStore(run_state_redis)
    )
    app.state.chat_runs = chat_runs
    app.state.chat_service = ChatService(store=store, graph=graph, settings=settings, runs=chat_runs)

    yield
    logger.info("正在关闭应用...")
    await chat_runs.shutdown()


app = FastAPI(title="AnimeTracker Agent", version="3.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(trace_context_middleware)

app.include_router(chat_api.create_chat_router(
    prefix="/api/client/agent",
    auth_dep=verify_token,
    include_health=True,
))
app.include_router(chat_api.create_chat_router(
    prefix="/api/admin/agent/chat",
    auth_dep=require_admin,
))
app.include_router(admin_config_api.router)
app.include_router(import_api_api.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.agent_host, port=settings.agent_port, reload=True)
