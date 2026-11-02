from enum import Enum
from typing import Protocol, runtime_checkable


class AgentChatModelSlot(str, Enum):
    CLIENT_ROUTE = "client_route"
    CLIENT_SEARCH = "client_search"
    CLIENT_DISCOVER = "client_discover"
    CLIENT_RECOMMEND = "client_recommend"
    ADMIN_NODE = "admin_node"


@runtime_checkable
class BusinessApi(Protocol):
    """已经绑定用户凭据的 Business 调用面。

    与 `BusinessGateway` 的区别只有一个：**没有 `token` 参数**。同一次 run 里 token 是常量，
    每次调用都传是接口泄漏。用 `BusinessGateway.for_user(token)` 获得一个实例。
    """

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
    ) -> dict | list | None: ...
    def batch_subjects(
        self, subject_ids: list[int], *, exclude_collected: bool
    ) -> dict | list | None: ...
    def save_collection(
        self,
        subject_id: int,
        *,
        collection_type: int,
        rate: int | None = None,
        ep_status: int | None = None,
    ) -> dict | list | None: ...
    def search_subjects(self, query: str, *, size: int = 15) -> dict | list | None: ...
    def batch_evidence(self, subject_ids: list[int]) -> dict | list | None: ...
    def lexical_search(self, query: dict) -> dict | list | None: ...
    def resolve_evidence(
        self, entity_type: str, entity_ids: list[int]
    ) -> dict | list | None: ...


@runtime_checkable
class BusinessGateway(Protocol):
    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        token: str | None = None,
        json_body: dict | None = None,
    ) -> dict | list | None: ...
    def batch_subjects(
        self,
        subject_ids: list[int],
        *,
        token: str | None,
        exclude_collected: bool,
    ) -> dict | list | None: ...
    def save_collection(
        self,
        subject_id: int,
        *,
        collection_type: int,
        token: str | None,
        rate: int | None = None,
        ep_status: int | None = None,
    ) -> dict | list | None: ...
    def search_subjects(
        self,
        query: str,
        *,
        token: str | None,
        size: int = 15,
    ) -> dict | list | None: ...
    def batch_evidence(
        self,
        subject_ids: list[int],
        *,
        token: str | None,
    ) -> dict | list | None: ...
    def lexical_search(self, query: dict, *, token: str | None) -> dict | list | None: ...
    def resolve_evidence(
        self,
        entity_type: str,
        entity_ids: list[int],
        *,
        token: str | None,
    ) -> dict | list | None: ...
    def for_user(self, token: str | None) -> "BusinessApi":
        """绑定凭据，返回不再需要每次传 token 的调用面（expand 期与旧方法并存）。"""
        ...


@runtime_checkable
class AgentLlmFactoryPort(Protocol):
    @property
    def provider(self) -> str: ...
    def create(self, slot: AgentChatModelSlot, *, temperature: float | None = None): ...
