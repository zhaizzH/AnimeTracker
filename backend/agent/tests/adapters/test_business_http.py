"""adapters.business_http 的测试。"""
from __future__ import annotations

from unittest.mock import patch, MagicMock

import httpx

from app.adapters.business_http import HttpBusinessGateway
from app.agent.ports import BusinessOutcome


def _status_error(status: int, body: dict | None = None) -> httpx.HTTPStatusError:
    request = httpx.Request("GET", "http://localhost:8080/x")
    response = httpx.Response(status, request=request, json=body if body is not None else {})
    return httpx.HTTPStatusError("boom", request=request, response=response)


class TestBatchEvidence:
    def test_calls_correct_endpoint(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": []}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp) as mock_request:
            gw.batch_evidence([1, 2, 3], token="test-token")

        mock_request.assert_called_once()
        call_args = mock_request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1] == "http://localhost:8080/api/client/evidence/batch"
        assert call_args.kwargs["json"] == {"subjectIds": [1, 2, 3]}
        assert call_args.kwargs["headers"]["Authorization"] == "Bearer test-token"

    def test_returns_data_field(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": [{"subjectId": 1, "name": "Test"}]}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp):
            result = gw.batch_evidence([1], token=None)

        assert result.ok is True
        assert result.data == [{"subjectId": 1, "name": "Test"}]

    def test_missing_data_in_success_envelope_returns_none(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 200, "message": "success"}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp):
            result = gw.request("GET", "/api/client/collections/84", token=None)

        assert result.ok is True
        assert result.data is None

    def test_handles_timeout(self):
        import httpx
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch("httpx.request", side_effect=httpx.TimeoutException("timeout")):
            result = gw.batch_evidence([1], token=None)

        assert result.outcome is BusinessOutcome.UNKNOWN
        assert result.indeterminate is True
        assert result.message == "后端服务超时"

    def test_handles_connection_error(self):
        import httpx
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch("httpx.request", side_effect=httpx.ConnectError("refused")):
            result = gw.batch_evidence([1], token=None)

        assert result.outcome is BusinessOutcome.UNAVAILABLE
        assert result.retryable is True
        assert "不可用" in result.message


class TestResolveEvidence:
    def test_calls_entity_resolve_endpoint(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": [{"subjectId": 42}]}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp) as mock_request:
            result = gw.resolve_evidence("PERSON", [7, 8], token="test-token")

        assert result.data == [{"subjectId": 42}]
        call_args = mock_request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1] == "http://localhost:8080/api/client/evidence/resolve"
        assert call_args.kwargs["json"] == {"entityType": "PERSON", "ids": [7, 8]}
        assert call_args.kwargs["headers"]["Authorization"] == "Bearer test-token"


class TestSaveCollection:
    def test_calls_save_endpoint_with_type_body(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 200, "message": "success"}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp) as mock_request:
            result = gw.save_collection(84, collection_type=3, token="test-token")

        # Result<Void> 成功信封无 data，适配器归一化为 None
        assert result.ok is True
        assert result.data is None
        call_args = mock_request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1] == "http://localhost:8080/api/client/collections/84/save"
        assert call_args.kwargs["json"] == {"type": 3, "rate": None, "epStatus": None}
        assert call_args.kwargs["headers"]["Authorization"] == "Bearer test-token"

    def test_passes_optional_rate_and_ep_status(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 200, "message": "success"}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp) as mock_request:
            gw.save_collection(7, collection_type=2, token=None, rate=9, ep_status=12)

        assert mock_request.call_args.kwargs["json"] == {"type": 2, "rate": 9, "epStatus": 12}


class TestOutcomeClassification:
    """三个 except 各造一个 outcome；写路径的超时必须是 UNKNOWN。"""

    def test_success_is_ok(self):
        gw = HttpBusinessGateway("http://localhost:8080")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": {"id": 1}}
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.request", return_value=mock_resp):
            result = gw.request("GET", "/api/client/subjects/1")

        assert result.outcome is BusinessOutcome.OK
        assert result.data == {"id": 1}

    def test_conflict_is_rejected(self):
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch(
            "httpx.request",
            side_effect=_status_error(409, {"code": 409, "message": "收藏无变化"}),
        ):
            result = gw.request("POST", "/api/client/collections/84/save")

        assert result.outcome is BusinessOutcome.REJECTED
        assert result.code == 409
        assert result.message == "收藏无变化"
        assert result.retryable is False

    def test_server_error_is_unavailable(self):
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch(
            "httpx.request",
            side_effect=_status_error(503, {"code": 503, "message": "服务维护中"}),
        ):
            result = gw.request("GET", "/api/client/subjects/1")

        assert result.outcome is BusinessOutcome.UNAVAILABLE
        assert result.code == 503

    def test_rate_limit_is_unavailable(self):
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch(
            "httpx.request",
            side_effect=_status_error(429, {"code": 429, "message": "请求过快"}),
        ):
            result = gw.request("GET", "/api/client/subjects/1")

        assert result.outcome is BusinessOutcome.UNAVAILABLE
        assert result.code == 429

    def test_unauthorized_keeps_user_facing_message(self):
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch("httpx.request", side_effect=_status_error(401, {"code": 401})):
            result = gw.request("GET", "/api/client/collections/84")

        assert result.outcome is BusinessOutcome.REJECTED
        assert result.code == 401
        assert result.message == "登录已过期，请重新登录"

    def test_non_json_error_body_falls_back_to_status(self):
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch("httpx.request", side_effect=_status_error(500, {})):
            result = gw.request("GET", "/api/client/subjects/1")

        assert result.outcome is BusinessOutcome.UNAVAILABLE
        assert "500" in result.message

    def test_save_timeout_is_indeterminate(self):
        """写超时可能已经生效：不许重试，先读一次状态对账。"""
        gw = HttpBusinessGateway("http://localhost:8080")

        with patch("httpx.request", side_effect=httpx.TimeoutException("timeout")):
            result = gw.save_collection(84, collection_type=3, token=None)

        assert result.indeterminate is True
        assert result.retryable is False
