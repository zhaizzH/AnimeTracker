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

    OK = "ok"
    REJECTED = "rejected"
    UNAVAILABLE = "unavailable"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class BusinessEnvelope:

    outcome: BusinessOutcome
    data: Any = None
    code: int | None = None
    message: str = ""

    @property
    def ok(self) -> bool:
        return self.outcome is BusinessOutcome.OK

    @property
    def retryable(self) -> bool:
        return self.outcome is BusinessOutcome.UNAVAILABLE

    @property
    def indeterminate(self) -> bool:
        return self.outcome is BusinessOutcome.UNKNOWN

@dataclass(frozen=True)
class AgentRuntimeBudget:

    tool_call_limit: int
    model_call_limit: int
    recursion_limit: int

@runtime_checkable
class BusinessApi(Protocol):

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

    def for_user(self, token: str | None) -> "BusinessApi":
        ...

@runtime_checkable
class AgentLlmFactoryPort(Protocol):
    @property
    def provider(self) -> str: ...
    def create(self, slot: AgentChatModelSlot, *, temperature: float | None = None): ...
