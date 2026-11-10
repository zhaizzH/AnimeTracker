"""Business 响应信封的解析契约。

Business 的 `HttpBusinessGateway` 已经把 `{code,message,data}` 拆掉、把 `data` 交给领域层，
但 `data` 本身还有三种形状：`{items: [...]}`、`{content: [...]}`、裸数组。此前三个消费方
各自猜键名（`app/rag/authority.py`、`app/rag/entity_resolution.py`、
`app/agent/client/actions/subject_resolution.py`），新端点加一种包装就会落在其中一处之外。

本模块是唯一一处解析点；错误形状与发布指针也一并收进来。
"""

from __future__ import annotations

import pytest

from app.agent.ports import BusinessEnvelope, BusinessOutcome
from app.adapters.business_envelope import (
    classify,
    result_payload,
    error_message,
    index_version,
    is_error,
    items,
)


class TestItems:
    @pytest.mark.parametrize(
        "response",
        [
            {"items": [{"subjectId": 1}, {"subjectId": 2}]},
            {"content": [{"subjectId": 1}, {"subjectId": 2}]},
            {"candidates": [{"subjectId": 1}, {"subjectId": 2}]},
            {"data": [{"subjectId": 1}, {"subjectId": 2}]},
            [{"subjectId": 1}, {"subjectId": 2}],
        ],
        ids=["items", "content", "candidates", "data", "bare-list"],
    )
    def test_five_shapes_give_the_same_rows(self, response):
        """三种键名与裸数组必须等价——这正是三个消费方此前各自猜的那件事。"""
        assert items(response) == [{"subjectId": 1}, {"subjectId": 2}]

    def test_key_priority_is_fixed(self):
        """同时出现时以固定顺序取第一个，避免不同端点行为漂移。"""
        response = {"items": [1], "content": [2], "candidates": [3], "data": [4]}

        assert items(response) == [1]

    @pytest.mark.parametrize(
        "response",
        [None, {}, {"items": None}, {"items": "not-a-list"}, 42, "text"],
        ids=["none", "empty-dict", "items-null", "items-not-list", "int", "str"],
    )
    def test_unusable_shapes_are_none_not_empty(self, response):
        """`None` = 形状无法识别（必须 fail-closed）；`[]` 是合法的空结果。"""
        assert items(response) is None

    def test_empty_list_stays_empty(self):
        assert items({"items": []}) == []


class TestError:
    def test_error_flag_detected(self):
        assert is_error({"error": True, "message": "后端服务超时"}) is True

    @pytest.mark.parametrize("response", [None, [], {"items": []}, {"error": False}])
    def test_non_error_shapes(self, response):
        assert is_error(response) is False

    def test_message_is_surfaced_verbatim(self):
        assert error_message({"error": True, "message": "登录已过期，请重新登录"}) == "登录已过期，请重新登录"

    def test_missing_message_falls_back(self):
        assert error_message({"error": True}) == "业务侧返回未知错误"


class TestIndexVersion:
    def test_accepts_camel_and_snake(self):
        assert index_version({"indexVersion": "v2026-11"}) == "v2026-11"
        assert index_version({"index_version": "v2026-11"}) == "v2026-11"

    def test_strips_surrounding_space(self):
        assert index_version({"indexVersion": "  v1  "}) == "v1"

    @pytest.mark.parametrize(
        "value",
        [None, "", "   ", "a:b", "has space", 42],
        ids=["none", "empty", "blank", "colon", "whitespace", "int"],
    )
    def test_rejects_unusable_release_pointers(self, value):
        assert index_version({"indexVersion": value}) is None

    def test_non_mapping_returns_none(self):
        assert index_version(["v1"]) is None



class TestClassify:
    """``classify`` 是「一次 Business 响应 → 信封」的唯一构造点。"""

    def test_success_payload_is_ok_with_data(self):
        envelope = classify({"items": [1]})
        assert envelope.outcome is BusinessOutcome.OK
        assert envelope.data == {"items": [1]}
        assert envelope.code is None

    def test_bare_list_success(self):
        assert classify([{"subjectId": 1}]).outcome is BusinessOutcome.OK

    def test_timeout_is_unknown(self):
        """超时的写可能已经生效：不许重试，先读状态对账。"""
        envelope = classify({"error": True, "message": "后端服务超时"}, timed_out=True)
        assert envelope.outcome is BusinessOutcome.UNKNOWN
        assert envelope.indeterminate is True
        assert envelope.retryable is False

    @pytest.mark.parametrize("code", [500, 503])
    def test_server_error_is_unavailable(self, code):
        envelope = classify({"error": True, "code": code, "message": "后端返回错误"})
        assert envelope.outcome is BusinessOutcome.UNAVAILABLE
        assert envelope.code == code
        assert envelope.retryable is True

    def test_rate_limit_is_unavailable(self):
        """429 是 4xx，但要做的是「等一会儿」，不是「改请求」。"""
        envelope = classify({"error": True, "code": 429, "message": "限流"})
        assert envelope.outcome is BusinessOutcome.UNAVAILABLE
        assert envelope.retryable is True

    @pytest.mark.parametrize("code", [400, 401, 403, 404, 409])
    def test_client_error_is_rejected(self, code):
        envelope = classify({"error": True, "code": code, "message": "拒绝"})
        assert envelope.outcome is BusinessOutcome.REJECTED
        assert envelope.code == code
        assert envelope.retryable is False

    def test_error_without_code_is_unavailable(self):
        """连接失败没有 HTTP 码；归入可重试而不是「请求有错」。"""
        envelope = classify({"error": True, "message": "后端服务不可用: connect"})
        assert envelope.outcome is BusinessOutcome.UNAVAILABLE
        assert envelope.code is None

    def test_message_survives(self):
        envelope = classify({"error": True, "code": 401, "message": "登录已过期，请重新登录"})
        assert envelope.message == "登录已过期，请重新登录"

    def test_envelope_passes_through(self):
        original = BusinessEnvelope(outcome=BusinessOutcome.REJECTED, code=409)
        assert classify(original) is original

    def test_is_error_and_message_accept_envelopes(self):
        rejected = BusinessEnvelope(outcome=BusinessOutcome.REJECTED, code=409, message="NOOP")
        assert is_error(rejected) is True
        assert error_message(rejected) == "NOOP"
        ok = BusinessEnvelope(outcome=BusinessOutcome.OK, data=[1])
        assert is_error(ok) is False
        assert items(ok) == [1]

    def test_items_of_failed_envelope_is_none(self):
        rejected = BusinessEnvelope(outcome=BusinessOutcome.REJECTED, code=409)
        assert items(rejected) is None


class TestResultPayload:
    """``result_payload`` 把信封还原成消费方认识的 dict，并带出可否重试的判据。"""

    def test_success_returns_payload(self):
        assert result_payload(classify({"items": [1]})) == {"items": [1]}

    def test_rejected_carries_code(self):
        payload = result_payload(classify({"error": True, "code": 409, "message": "无变化"}))
        assert payload == {"error": True, "code": 409, "message": "无变化"}
        assert "indeterminate" not in payload and "retryable" not in payload

    def test_unavailable_is_marked_retryable(self):
        payload = result_payload(classify({"error": True, "message": "连接失败"}))
        assert payload["retryable"] is True
        assert "indeterminate" not in payload

    def test_timeout_is_marked_indeterminate_not_retryable(self):
        payload = result_payload(classify({"error": True, "message": "超时"}, timed_out=True))
        assert payload["indeterminate"] is True
        assert "retryable" not in payload

    def test_raw_dict_passes_through(self):
        assert result_payload({"items": [1]}) == {"items": [1]}
