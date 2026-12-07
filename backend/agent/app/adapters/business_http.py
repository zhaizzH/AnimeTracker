from __future__ import annotations

from typing import Any

import httpx

from app.adapters.business_envelope import classify
from app.agent.ports import BusinessApi, BusinessEnvelope, BusinessGateway
from app.shared.observability import get_trace_id

def _unwrap(body: Any) -> Any:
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
        return self.request(
            "POST",
            "/api/client/evidence/resolve",
            token=token,
            json_body={"entityType": entity_type, "ids": entity_ids},
        )

class BoundBusinessGateway(BusinessApi):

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
