
from __future__ import annotations

from app.agent.client.collections import build_collection_read_tools
from app.adapters.business_http import HttpBusinessGateway
from app.chat.user import UserInfo

_USER = UserInfo(user_id=2, username="tester", role="USER", token="tok-abc")

class _Business(HttpBusinessGateway):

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
