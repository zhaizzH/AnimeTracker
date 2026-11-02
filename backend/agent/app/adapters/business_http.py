from __future__ import annotations

import httpx

from app.agent.ports import BusinessApi, BusinessGateway
from app.shared.observability import get_trace_id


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
        """绑定凭据；这是调用点的迁移目标（见 ADR 0005 的单入口/单认证边界）。"""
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
    ) -> dict | list | None:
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
            return {"error": True, "message": "后端服务超时"}
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                return {"error": True, "code": 401, "message": "登录已过期，请重新登录"}
            try:
                error_body = e.response.json()
            except ValueError:
                error_body = {}
            return {
                "error": True,
                "code": error_body.get("code", e.response.status_code),
                "message": error_body.get("message", f"后端返回错误: {e.response.status_code}"),
            }
        except httpx.RequestError as e:
            return {"error": True, "message": f"后端服务不可用: {str(e)}"}
        if isinstance(body, dict):
            # 业务侧成功响应使用 {code,message,data} 信封。成功接口在 result 为 null 时
            # 可能省略 data；此时不要把信封泄漏给领域层调用方。
            if "data" in body:
                return body["data"]
            if "code" in body and "message" in body:
                return None
        return body

    def batch_subjects(self, subject_ids: list[int], *, token: str | None, exclude_collected: bool) -> dict | list | None:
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
    ) -> dict | list | None:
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

    def search_subjects(self, query: str, *, token: str | None, size: int = 15) -> dict | list | None:
        return self.request(
            "GET",
            "/api/client/subjects/search",
            params={"q": query, "page": 1, "size": size},
            token=token,
        )

    def batch_evidence(self, subject_ids: list[int], *, token: str | None) -> dict | list | None:
        return self.request(
            "POST",
            "/api/client/evidence/batch",
            token=token,
            json_body={"subjectIds": subject_ids},
        )

    def lexical_search(self, query: dict, *, token: str | None) -> dict | list | None:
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
    ) -> dict | list | None:
        """通过 Business 的受限实体关系查询解析安全 Subject 候选。"""
        return self.request(
            "POST",
            "/api/client/evidence/resolve",
            token=token,
            json_body={"entityType": entity_type, "ids": entity_ids},
        )


class BoundBusinessGateway(BusinessApi):
    """把 token 绑定在构造上的 Business 调用面。

    expand 期与 `BusinessGateway` 并存：调用点分批从「每次传 token」迁到这里，
    迁完之后再从网关方法上删掉 `token` 参数（contract）。
    """

    def __init__(self, inner: BusinessGateway, token: str | None) -> None:
        self._inner = inner
        self._token = token

    def request(self, method, path, *, params=None, json_body=None):
        return self._inner.request(
            method, path, params=params, token=self._token, json_body=json_body
        )

    def batch_subjects(self, subject_ids, *, exclude_collected):
        return self._inner.batch_subjects(
            subject_ids, token=self._token, exclude_collected=exclude_collected
        )

    def save_collection(self, subject_id, *, collection_type, rate=None, ep_status=None):
        return self._inner.save_collection(
            subject_id,
            collection_type=collection_type,
            token=self._token,
            rate=rate,
            ep_status=ep_status,
        )

    def search_subjects(self, query, *, size=15):
        return self._inner.search_subjects(query, token=self._token, size=size)

    def batch_evidence(self, subject_ids):
        return self._inner.batch_evidence(subject_ids, token=self._token)

    def lexical_search(self, query):
        return self._inner.lexical_search(query, token=self._token)

    def resolve_evidence(self, entity_type, entity_ids):
        return self._inner.resolve_evidence(entity_type, entity_ids, token=self._token)
