"""收藏读取工具的凭据绑定。

本文件补的是**迁移时暴露的覆盖洞**：这四个工具此前没有任何直接用例，把
`business.request(..., token=user.token)` 改成 `business.for_user(user.token)`
之后，即使 token 绑错也不会红。

断言口径与 `test_collection_progress.py` 一致：用替身记录 `(method, path, token)`。
"""

from __future__ import annotations

from app.agent.client.collections import build_collection_read_tools
from app.adapters.business_http import HttpBusinessGateway
from app.chat.user import UserInfo

_USER = UserInfo(user_id=2, username="tester", role="USER", token="tok-abc")


class _Business(HttpBusinessGateway):
    """真实网关，只把 `request` 换成记录器。

    **不要**在这里自己实现 `for_user`：那会把被测的绑定逻辑替身掉，
    于是「for_user 丢掉 token」这种变异也能绿（本文件第一版就是这样假绿的）。
    """

    def __init__(self, response=None):
        super().__init__("http://business.test")
        self.calls: list[tuple[str, str, str | None]] = []
        self.params: list[dict] = []
        self._response = response if response is not None else {"content": []}
        self.request = self._record  # type: ignore[method-assign]

    def _record(self, method, path, *, params=None, token=None, json_body=None):
        self.calls.append((method, path, token))
        self.params.append(dict(params or {}))
        return self._response


def _tools(business):
    tools = build_collection_read_tools(business)
    by_name = {tool.name: tool for tool in tools}
    return by_name


class TestTokenIsBound:
    def test_list_binds_user_token(self):
        business = _Business()
        _tools(business)["get_my_collections"].invoke({"type": 0, "page": 1, "size": 20, "user": _USER})

        assert business.calls == [("GET", "/api/client/collections", "tok-abc")]

    def test_single_subject_binds_user_token(self):
        business = _Business()
        _tools(business)["get_my_collection"].invoke({"subject_id": 84, "user": _USER})

        assert business.calls == [("GET", "/api/client/collections/84", "tok-abc")]

    def test_stats_binds_user_token(self):
        business = _Business()
        _tools(business)["get_my_stats"].invoke({"user": _USER})

        assert business.calls == [("GET", "/api/client/collections/counts", "tok-abc")]

    def test_watch_profile_binds_user_token(self):
        business = _Business()
        _tools(business)["get_my_watch_profile"].invoke({"cap": 10, "user": _USER})

        assert business.calls == [("GET", "/api/client/collections", "tok-abc")]


class TestFilters:
    def test_type_zero_is_not_sent(self):
        business = _Business()
        _tools(business)["get_my_collections"].invoke({"type": 0, "page": 1, "size": 20, "user": _USER})

        # 0 表示「全部」，不是有效筛选值；带了会让后端按 type=0 过滤
        assert business.params == [{"page": 1, "size": 20}]

    def test_type_is_forwarded_when_set(self):
        business = _Business()
        _tools(business)["get_my_collections"].invoke({"type": 3, "page": 2, "size": 5, "user": _USER})

        assert business.params == [{"page": 2, "size": 5, "type": 3}]

    def test_missing_user_is_rejected_before_any_request(self):
        business = _Business()

        result = _tools(business)["get_my_stats"].invoke({"user": None})

        assert isinstance(result, dict) and result.get("error") is True
        assert business.calls == []
