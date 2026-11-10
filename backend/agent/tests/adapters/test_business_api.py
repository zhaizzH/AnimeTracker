"""`BusinessApi` / `for_user` 的绑定契约。

目标：把「每次调用都传 token」换成「构造时绑定凭据」。expand 与 contract 两片都已完成：
`BusinessGateway` 只剩 `for_user`，带 token 的方法是 `HttpBusinessGateway` 的实现细节，
由 `BoundBusinessGateway` 独占调用。协议与实现的返回类型由本文件末尾的对拍测试守住。
"""

from __future__ import annotations

import inspect
from dataclasses import FrozenInstanceError
from typing import Any, get_type_hints

import pytest

from app.agent.ports import BusinessApi, BusinessEnvelope, BusinessGateway, BusinessOutcome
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


class TestOutcomeContract:
    """`BusinessOutcome` 是消费方「重试 / 降级 / 告知用户」的唯一判据。

    钉两类东西：枚举值与线上日志的绑定（改值等于改监控），以及三种派生属性的
    真值表（多写一个 True 会让写操作在超时后被重试，重复写）。
    """

    def test_members_are_stable_wire_values(self):
        assert {member.name: member.value for member in BusinessOutcome} == {
            "OK": "ok",
            "REJECTED": "rejected",
            "UNAVAILABLE": "unavailable",
            "UNKNOWN": "unknown",
        }

    def test_members_serialize_as_plain_strings(self):
        # str 子类：写进 jsonl 事件与日志时不需要额外转换
        assert isinstance(BusinessOutcome.UNAVAILABLE, str)
        assert BusinessOutcome.REJECTED == "rejected"

    @pytest.mark.parametrize(
        "outcome, ok, retryable, indeterminate",
        [
            (BusinessOutcome.OK, True, False, False),
            (BusinessOutcome.REJECTED, False, False, False),
            (BusinessOutcome.UNAVAILABLE, False, True, False),
            (BusinessOutcome.UNKNOWN, False, False, True),
        ],
    )
    def test_derived_flags(self, outcome, ok, retryable, indeterminate):
        envelope = BusinessEnvelope(outcome=outcome)

        assert envelope.ok is ok
        assert envelope.retryable is retryable
        assert envelope.indeterminate is indeterminate

    def test_unknown_is_not_retryable(self):
        """超时的写操作可能已经生效；重试会重复写。Business 侧虽有 CAS 兑保证，
        但消费方不能依赖它——判据必须在这里。"""
        assert BusinessEnvelope(outcome=BusinessOutcome.UNKNOWN).retryable is False

    def test_envelope_is_immutable(self):
        envelope = BusinessEnvelope(outcome=BusinessOutcome.OK, data=[1])

        with pytest.raises(FrozenInstanceError):
            envelope.outcome = BusinessOutcome.REJECTED

    def test_error_fields_default_to_empty(self):
        envelope = BusinessEnvelope(outcome=BusinessOutcome.OK)

        assert (envelope.data, envelope.code, envelope.message) == (None, None, "")


# --------------------------------------------------------------------------- #
# 协议一致性：声明与实现必须逐方法对拍
# --------------------------------------------------------------------------- #

_PROTOCOL_METHODS = (
    "request",
    "batch_subjects",
    "save_collection",
    "search_subjects",
    "batch_evidence",
    "lexical_search",
    "resolve_evidence",
)


@pytest.mark.parametrize("impl", [HttpBusinessGateway, BoundBusinessGateway])
@pytest.mark.parametrize("name", _PROTOCOL_METHODS)
def test_implementation_returns_envelope(impl, name):
    """``@runtime_checkable`` 只查方法名：返回类型写错时 isinstance 照样通过。

    这条对拍测试才是「协议不说谎」的守卫。缺注解也算失败（``get_type_hints`` 返回空）。
    """
    hints = get_type_hints(getattr(impl, name))

    assert hints.get("return") is BusinessEnvelope, (
        f"{impl.__name__}.{name} 的返回注解是 {hints.get('return')!r}，"
        "与 BusinessApi 声明的 BusinessEnvelope 不一致"
    )


@pytest.mark.parametrize("impl", [HttpBusinessGateway, BoundBusinessGateway])
@pytest.mark.parametrize("name", _PROTOCOL_METHODS)
def test_implementation_covers_protocol_parameters(impl, name):
    """协议声明的参数，实现必须都能接住（多出的默认参数允许）。"""
    protocol_params = set(inspect.signature(getattr(BusinessApi, name)).parameters) - {"self"}
    impl_params = set(inspect.signature(getattr(impl, name)).parameters) - {"self"}

    assert protocol_params <= impl_params, (
        f"{impl.__name__}.{name} 缺少协议声明的参数：{sorted(protocol_params - impl_params)}"
    )
