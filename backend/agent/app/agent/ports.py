from dataclasses import dataclass
from enum import Enum
from typing import Any, Protocol, runtime_checkable


class AgentChatModelSlot(str, Enum):
    CLIENT_ROUTE = "client_route"
    CLIENT_SEARCH = "client_search"
    CLIENT_DISCOVER = "client_discover"
    CLIENT_RECOMMEND = "client_recommend"
    ADMIN_NODE = "admin_node"


class BusinessOutcome(str, Enum):
    """一次 Business 调用的结局。决定调用方「重试 / 降级 / 告知用户」三选一。

    判据在适配器里一次做定，不在消费方再猜：

    - ``OK``：2xx 且载荷可解析。读 ``data``。
    - ``REJECTED``：4xx（含 401/403/404/409），Business 明确拒绝。不重试；按 ``code`` 分支。
    - ``UNAVAILABLE``：5xx / 429 / 连接失败。可重试或降级。
    - ``UNKNOWN``：超时（读）或写操作无回执。不许重试写；先读状态对账。

    ``429`` 归到 ``UNAVAILABLE`` 而不是 ``REJECTED``：它虽是 4xx，但用户要做的是
    「等一会儿」，不是「改请求」。
    """

    OK = "ok"
    REJECTED = "rejected"
    UNAVAILABLE = "unavailable"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class BusinessEnvelope:
    """Business 调用的唯一结果形状：结局 + 载荷 + 错误语义。

    取代 7 个方法各自返回的 ``dict | list | None``——那个签名对载荷什么都没声明，
    于是信封知识泄漏到消费方各自猜键名。

    ``data`` 的形状仍按端点不同（见 ``app/adapters/business_envelope.py`` 的 ``items()``），
    但「这次调用发生了什么」不再由消费方推断。

    ``code`` 只在 ``REJECTED`` / ``UNAVAILABLE`` 时有值：Business 的错误码即 HTTP
    状态码（见 Java 侧 ``ErrorType``），没有独立业务码体系。
    """

    outcome: BusinessOutcome
    data: Any = None
    code: int | None = None
    message: str = ""

    @property
    def ok(self) -> bool:
        """读路径的唯一成功判据；写路径另判 ``indeterminate``。"""
        return self.outcome is BusinessOutcome.OK

    @property
    def retryable(self) -> bool:
        """只有 ``UNAVAILABLE`` 能原样重试；``UNKNOWN`` 重试会重复写。"""
        return self.outcome is BusinessOutcome.UNAVAILABLE

    @property
    def indeterminate(self) -> bool:
        """写操作是否可能已经生效：超时后 Business 收到了但没回执。

        为真时不许重试，改为读一次目标状态对账。Business 侧的写是绝对值覆盖或
        CAS（``CollectionProgressItemExecutor``），对账是安全且足够的。
        """
        return self.outcome is BusinessOutcome.UNKNOWN


@dataclass(frozen=True)
class AgentRuntimeBudget:
    """域 agent 单次 run 的预算（design D6）。

    无默认值：组合根必须显式提供，测试替身与新调用点无法静默绕过配置。
    历史窗口的预算不在这里——它属于 ChatService 自己的 Settings。
    """

    tool_call_limit: int
    model_call_limit: int
    recursion_limit: int


@runtime_checkable
class BusinessApi(Protocol):
    """已经绑定用户凭据的 Business 调用面。

    同一次 run 里 token 是常量，每次调用都传是接口泄漏。
    由 ``BusinessGateway.for_user(token)`` 产出，方法签名里不再出现 ``token``。
    """

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
    ) -> BusinessEnvelope: ...
    def batch_subjects(
        self, subject_ids: list[int], *, exclude_collected: bool
    ) -> BusinessEnvelope: ...
    def save_collection(
        self,
        subject_id: int,
        *,
        collection_type: int,
        rate: int | None = None,
        ep_status: int | None = None,
    ) -> BusinessEnvelope: ...
    def search_subjects(self, query: str, *, size: int = 15) -> BusinessEnvelope: ...
    def batch_evidence(self, subject_ids: list[int]) -> BusinessEnvelope: ...
    def lexical_search(self, query: dict) -> BusinessEnvelope: ...
    def resolve_evidence(
        self, entity_type: str, entity_ids: list[int]
    ) -> BusinessEnvelope: ...


@runtime_checkable
class PublicCatalogPort(Protocol):
    """免凭据的公开目录读。

    业务侧白名单：``GET /api/client/subjects/**``、``GET /api/client/tags/**``、
    ``POST /api/client/subjects/batch``、``POST /api/client/subjects/lexical-search``、
    ``POST /api/client/evidence/*`` 为 ``permitAll``（`SecurityConfig.java:80-85`）。
    其余 ``/api/client/**`` 需要身份，必须用 ``BusinessGateway.for_user(token)``。
    """

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
    ) -> BusinessEnvelope: ...


@runtime_checkable
class BusinessGateway(PublicCatalogPort, Protocol):
    """认证入口：凭据在构造时绑定，调用面见 ``BusinessApi``。

    公开目录读免凭据（继承 ``PublicCatalogPort``）；
    带用户身份的调用一律走 ``for_user(token)``（ADR 0005）。
    """

    def for_user(self, token: str | None) -> "BusinessApi":
        """绑定凭据，返回不再需要每次传 token 的调用面。"""
        ...


@runtime_checkable
class AgentLlmFactoryPort(Protocol):
    @property
    def provider(self) -> str: ...
    def create(self, slot: AgentChatModelSlot, *, temperature: float | None = None): ...
