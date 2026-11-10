from __future__ import annotations

from typing import Any

import httpx

from app.adapters.business_envelope import classify
from app.agent.ports import BusinessApi, BusinessEnvelope, BusinessGateway
from app.shared.observability import get_trace_id


def _unwrap(body: Any) -> Any:
    """业务侧成功信封 ``{code,message,data}`` → ``data``；``Result<Void>`` 时省略 data。"""
    if isinstance(body, dict):
        if "data" in body:
            return body["data"]
        if "code" in body and "message" in body:
            return None
    return body


def _build_headers(token: str | None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    trace_id = get_trace_id()
    if trace_id:
        headers["X-Request-ID"] = trace_id
    return headers


class HttpBusinessGateway(BusinessGateway):
    def __init__(self, base_url: str, timeout_seconds: float = 10.0):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    def for_user(self, token: str | None) -> BusinessApi:
        """绑定凭据；调用方唯一的认证入口（ADR 0005 的单入口/单认证边界）。"""
        return BoundBusinessGateway(self, token)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        token: str | None = None,
        json_body: dict | None = None,
        timeout_seconds: float | None = None,
    ) -> BusinessEnvelope:
        headers = _build_headers(token)
        try:
            resp = httpx.request(
                method,
                f"{self._base_url}{path}",
                params=params,
                json=json_body,
                headers=headers,
                timeout=timeout_seconds if timeout_seconds is not None else self._timeout,
                trust_env=False,
            )
            resp.raise_for_status()
            body = resp.json()
        except httpx.TimeoutException:
            # 写操作可能已在 Business 侧生效：UNKNOWN，不重试，先读状态对账。
            return classify({"error": True, "message": "后端服务超时"}, timed_out=True)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                return classify({"error": True, "code": 401, "message": "登录已过期，请重新登录"})
            try:
                error_body = e.response.json()
            except ValueError:
                error_body = {}
            return classify(
                {
                    "error": True,
                    "code": error_body.get("code", e.response.status_code),
                    "message": error_body.get("message", f"后端返回错误: {e.response.status_code}"),
                }
            )
        except httpx.RequestError as e:
            return classify({"error": True, "message": f"后端服务不可用: {str(e)}"})
        # 成功响应使用 {code,message,data} 信封；result 为 null 时可能省略 data。
        # 不要把信封泄漏给领域层调用方。
        return classify(_unwrap(body))

    def batch_subjects(
        self, subject_ids: list[int], *, token: str | None, exclude_collected: bool
    ) -> BusinessEnvelope:
        return self.request(
            "POST",
            "/api/client/subjects/batch",
            token=token,
            json_body={"subjectIds": subject_ids, "excludeCollected": exclude_collected},
        )

    def save_collection(
        self,
        subject_id: int,
        *,
        collection_type: int,
        token: str | None,
        rate: int | None = None,
        ep_status: int | None = None,
    ) -> BusinessEnvelope:
        """写入/更新收藏类型。Business DTO 字段为 type(1-5)、rate(0-10)、epStatus(>=0)。

        成功返回 Result<Void>（适配器归一化为 None）；已收藏且无变化返回 409，
        条目不存在返回 404，均由上层按错误语义解释。
        """
        return self.request(
            "POST",
            f"/api/client/collections/{subject_id}/save",
            token=token,
            json_body={"type": collection_type, "rate": rate, "epStatus": ep_status},
        )

    def search_subjects(self, query: str, *, token: str | None, size: int = 15) -> BusinessEnvelope:
        return self.request(
            "GET",
            "/api/client/subjects/search",
            params={"q": query, "page": 1, "size": size},
            token=token,
        )

    def batch_evidence(self, subject_ids: list[int], *, token: str | None) -> BusinessEnvelope:
        return self.request(
            "POST",
            "/api/client/evidence/batch",
            token=token,
            json_body={"subjectIds": subject_ids},
        )

    def lexical_search(self, query: dict, *, token: str | None) -> BusinessEnvelope:
        """调用带版本的 MySQL FULLTEXT 检索契约。

        业务侧返回 ``{"indexVersion": "...", "candidates": [...]}``；
        调用方在查询 Redis 前会拒绝不含该版本号的响应。
        """
        return self.request(
            "POST",
            "/api/client/subjects/lexical-search",
            json_body=query,
            token=token,
        )

    def resolve_evidence(
        self,
        entity_type: str,
        entity_ids: list[int],
        *,
        token: str | None,
    ) -> BusinessEnvelope:
        """通过 Business 的受限实体关系查询解析安全 Subject 候选。"""
        return self.request(
            "POST",
            "/api/client/evidence/resolve",
            token=token,
            json_body={"entityType": entity_type, "ids": entity_ids},
        )


class BoundBusinessGateway(BusinessApi):
    """把 token 绑定在构造上的 Business 调用面。

    网关的带 token 方法（``HttpBusinessGateway`` 的私有实现）只由这里调用；
    其余代码一律通过 ``for_user(token)`` 拿绑定实例。
    """

    def __init__(self, inner: HttpBusinessGateway, token: str | None) -> None:
        self._inner = inner
        self._token = token

    def request(
        self, method: str, path: str, *, params: dict | None = None, json_body: dict | None = None
    ) -> BusinessEnvelope:
        return self._inner.request(
            method, path, params=params, token=self._token, json_body=json_body
        )

    def batch_subjects(
        self, subject_ids: list[int], *, exclude_collected: bool
    ) -> BusinessEnvelope:
        return self._inner.batch_subjects(
            subject_ids, token=self._token, exclude_collected=exclude_collected
        )

    def save_collection(
        self,
        subject_id: int,
        *,
        collection_type: int,
        rate: int | None = None,
        ep_status: int | None = None,
    ) -> BusinessEnvelope:
        return self._inner.save_collection(
            subject_id,
            collection_type=collection_type,
            token=self._token,
            rate=rate,
            ep_status=ep_status,
        )

    def search_subjects(self, query: str, *, size: int = 15) -> BusinessEnvelope:
        return self._inner.search_subjects(query, token=self._token, size=size)

    def batch_evidence(self, subject_ids: list[int]) -> BusinessEnvelope:
        return self._inner.batch_evidence(subject_ids, token=self._token)

    def lexical_search(self, query: dict) -> BusinessEnvelope:
        return self._inner.lexical_search(query, token=self._token)

    def resolve_evidence(
        self, entity_type: str, entity_ids: list[int]
    ) -> BusinessEnvelope:
        return self._inner.resolve_evidence(entity_type, entity_ids, token=self._token)
