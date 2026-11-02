"""Business 响应信封的解析契约。

Business 的 `HttpBusinessGateway` 已经把 `{code,message,data}` 拆掉、把 `data` 交给领域层，
但 `data` 本身还有三种形状：`{items: [...]}`、`{content: [...]}`、裸数组。此前三个消费方
各自猜键名（`app/rag/authority.py`、`app/rag/entity_resolution.py`、
`app/agent/client/actions/subject_resolution.py`），新端点加一种包装就会落在其中一处之外。

本模块是唯一一处解析点；错误形状与发布指针也一并收进来。
"""

from __future__ import annotations

import pytest

from app.adapters.business_envelope import (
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

