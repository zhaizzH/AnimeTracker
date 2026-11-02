"""`BusinessApi` / `for_user` 的绑定契约。

目标：把「每次调用都传 token」换成「构造时绑定凭据」。本片只做 expand——
旧 `BusinessGateway` 方法保持不变，新接口先存在、先被测试钉住，调用点再分批迁移。
"""

from __future__ import annotations

from typing import Any

from app.agent.ports import BusinessApi, BusinessGateway
from app.adapters.business_http import BoundBusinessGateway, HttpBusinessGateway


class _RecordingGateway:
    """记录每次调用的 (method, path, token, 其余参数)。"""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str | None, dict[str, Any]]] = []

    def _record(self, kind: str, token: str | None, **extra: Any) -> dict:
        self.calls.append((kind, extra.pop("path", ""), token, extra))
        return {"ok": True}

    def request(self, method, path, *, params=None, token=None, json_body=None):
        return self._record("request", token, method=method, path=path, params=params, json_body=json_body)

    def batch_subjects(self, subject_ids, *, token, exclude_collected):
        return self._record("batch_subjects", token, ids=list(subject_ids), exclude=exclude_collected)

    def save_collection(self, subject_id, *, collection_type, token, rate=None, ep_status=None):
        return self._record("save_collection", token, id=subject_id, type=collection_type, rate=rate, ep=ep_status)

    def search_subjects(self, query, *, token, size=15):
        return self._record("search_subjects", token, query=query, size=size)

    def batch_evidence(self, subject_ids, *, token):
        return self._record("batch_evidence", token, ids=list(subject_ids))

    def lexical_search(self, query, *, token):
        return self._record("lexical_search", token, query=query)

    def resolve_evidence(self, entity_type, entity_ids, *, token):
        return self._record("resolve_evidence", token, entity=entity_type, ids=list(entity_ids))

    def for_user(self, token):
        raise AssertionError("本用例用的是已被绑定的内层；不应再次绑定")


def _bound(token: str | None = "tok-123"):
    inner = _RecordingGateway()
    return inner, None, BoundBusinessGateway(inner, token)


class TestBoundGatewayInjectsToken:
    def test_request_binds_token(self):
        inner, _, api = _bound()

        api.request("GET", "/api/client/x", params={"a": 1})

        kind, path, token, extra = inner.calls[-1]
        assert (kind, path, token) == ("request", "/api/client/x", "tok-123")
        assert extra["params"] == {"a": 1}

    def test_every_gateway_method_binds_the_same_token(self):
        inner, _, api = _bound("t")

        api.batch_subjects([1, 2], exclude_collected=True)
        api.save_collection(7, collection_type=2, rate=8, ep_status=3)
        api.search_subjects("番剧", size=5)
        api.batch_evidence([7])
        api.lexical_search({"keywords": ["x"]})
        api.resolve_evidence("PERSON", [9])

        assert {token for _, _, token, _ in inner.calls} == {"t"}
        assert [kind for kind, _, _, _ in inner.calls] == [
            "batch_subjects",
            "save_collection",
            "search_subjects",
            "batch_evidence",
            "lexical_search",
            "resolve_evidence",
        ]

    def test_none_token_stays_none(self):
        inner, _, api = _bound(None)

        api.search_subjects("x")

        assert inner.calls[-1][2] is None


class TestProtocolShape:
    def test_bound_gateway_satisfies_business_api(self):
        _, _, api = _bound()

        assert isinstance(api, BusinessApi)

    def test_http_gateway_exposes_for_user(self):
        gateway = HttpBusinessGateway.__new__(HttpBusinessGateway)
        gateway.__dict__.update({"_base_url": "http://x", "_timeout": 1.0})

        api = gateway.for_user("tok")

        assert isinstance(api, BusinessApi)

    def test_gateway_protocol_declares_for_user(self):
        assert hasattr(BusinessGateway, "for_user")
