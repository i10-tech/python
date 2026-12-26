import asyncio
import unittest
from typing import Any, Dict
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest

from i10 import request
from i10.exceptions import (ApplicationError, I10Error, RateLimitError,
                            ValidationError)
from i10.version import get_version


@pytest.mark.parametrize("content", [b'"\xff"', b"\xff\xfe{", b"not-json"])
@pytest.mark.parametrize("status_code", [200, 429, 502])
class TestResponseDecodingErrors:
    def test_sync_preserves_status_and_headers(
        self, content: bytes, status_code: int
    ) -> None:
        headers = {"content-type": "application/json", "retry-after": "2"}
        response = Mock(content=content, status_code=status_code, headers=headers)
        req = request.Request[Dict[str, Any]]("/emails", {}, "get")

        with patch("i10.http_client_requests.requests.request", return_value=response):
            with pytest.raises(I10Error) as error:
                req.perform()

        assert error.value.code == (status_code if status_code >= 400 else 500)
        assert error.value.headers == headers
        assert error.value.message == "Failed to decode JSON response"

    def test_async_preserves_status_and_headers(
        self, content: bytes, status_code: int
    ) -> None:
        from i10.async_request import AsyncRequest
        from i10.http_client_httpx import HTTPXClient

        headers = {"content-type": "application/json", "retry-after": "2"}
        response = Mock(content=content, status_code=status_code, headers=headers)
        req = AsyncRequest[Dict[str, Any]]("/emails", {}, "get")

        with patch("i10.default_async_http_client", HTTPXClient()):
            with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as send:
                send.return_value = response
                with pytest.raises(I10Error) as error:
                    asyncio.run(req.perform())

        assert error.value.code == (status_code if status_code >= 400 else 500)
        assert error.value.headers == headers
        assert error.value.message == "Failed to decode JSON response"


class TestI10Request(unittest.TestCase):
    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_request_idempotency_key_is_set(self, mock_requests: MagicMock) -> None:
        mock_response = Mock()
        mock_response.content = b"{}"
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "application/json"}
        mock_response.json.return_value = {}

        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/test",
            params={},
            verb="post",
            options={"idempotency_key": "abc-123"},
        )

        req.perform()

        self.assertTrue(mock_requests.called, "Expected requests.request to be called")

        _, kwargs = mock_requests.call_args
        headers = kwargs["headers"]

        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(headers["Authorization"], "Bearer test_key")
        self.assertEqual(headers["User-Agent"], f"i10-python/{get_version()}")
        self.assertEqual(headers["Idempotency-Key"], "abc-123")

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_request_idempotency_key_is_not_set(self, mock_requests: MagicMock) -> None:
        mock_response = Mock()
        mock_response.content = b"{}"
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/json"}
        mock_response.json.return_value = {}

        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/test",
            params={},
            verb="post",
        )

        req.perform()

        self.assertTrue(mock_requests.called, "Expected requests.request to be called")

        _, kwargs = mock_requests.call_args
        headers = kwargs["headers"]

        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(headers["Authorization"], "Bearer test_key")
        self.assertEqual(headers["User-Agent"], f"i10-python/{get_version()}")
        self.assertNotIn(
            "Idempotency-Key", headers, "Idempotency-Key should not be set"
        )

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_non_json_preserves_http_status_when_client_error(
        self, mock_requests: MagicMock
    ) -> None:
        mock_response = Mock()
        mock_response.content = b"<html>rate limited</html>"
        mock_response.status_code = 429
        mock_response.headers = {
            "Content-Type": "text/html",
            "retry-after": "2",
        }
        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/emails",
            params={},
            verb="post",
        )

        with self.assertRaises(I10Error) as ctx:
            req.perform()

        err = ctx.exception
        self.assertEqual(err.code, 429)
        self.assertEqual(err.error_type, "application_error")
        self.assertIn("text/html", err.message)
        self.assertEqual(err.headers.get("retry-after"), "2")

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_non_json_preserves_http_status_when_server_error(
        self, mock_requests: MagicMock
    ) -> None:
        mock_response = Mock()
        mock_response.content = b""
        mock_response.status_code = 503
        mock_response.headers = {"content-type": "text/plain"}
        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/emails",
            params={},
            verb="get",
        )

        with self.assertRaises(I10Error) as ctx:
            req.perform()

        err = ctx.exception
        self.assertEqual(err.code, 503)
        self.assertEqual(err.error_type, "application_error")

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_non_json_falls_back_to_500_when_status_is_success(
        self, mock_requests: MagicMock
    ) -> None:
        mock_response = Mock()
        mock_response.content = b"<html>ok?</html>"
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "text/html; charset=utf-8"}
        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/emails",
            params={},
            verb="post",
        )

        with self.assertRaises(ApplicationError) as ctx:
            req.perform()

        err = ctx.exception
        self.assertEqual(err.code, 500)
        self.assertEqual(err.error_type, "application_error")
        self.assertIn("text/html", err.message)

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_invalid_json_preserves_http_status(self, mock_requests: MagicMock) -> None:
        mock_response = Mock()
        mock_response.content = b"not-json"
        mock_response.status_code = 502
        mock_response.headers = {"content-type": "application/json"}
        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/emails",
            params={},
            verb="get",
        )

        with self.assertRaises(I10Error) as ctx:
            req.perform()

        err = ctx.exception
        self.assertEqual(err.code, 502)
        self.assertEqual(err.error_type, "application_error")
        self.assertEqual(err.message, "Failed to decode JSON response")

    @patch("i10.http_client_requests.requests.request")
    @patch("i10.api_key", new="test_key")
    def test_json_error_uses_http_status_when_body_omits_status_code(
        self, mock_requests: MagicMock
    ) -> None:
        mock_response = Mock()
        mock_response.content = (
            b'{"name":"rate_limit_exceeded","message":"Too many requests"}'
        )
        mock_response.status_code = 429
        mock_response.headers = {
            "content-type": "application/json",
            "retry-after": "2",
        }
        mock_requests.return_value = mock_response

        req = request.Request[Dict[str, Any]](
            path="/emails",
            params={},
            verb="post",
        )

        with self.assertRaises(RateLimitError) as ctx:
            req.perform()

        err = ctx.exception
        self.assertEqual(err.code, 429)
        self.assertEqual(err.error_type, "rate_limit_exceeded")
        self.assertEqual(err.message, "Too many requests")
        self.assertEqual(err.headers.get("retry-after"), "2")


@pytest.mark.asyncio
class TestI10AsyncRequestHttpStatusErrors:
    async def test_async_non_json_preserves_http_status(self) -> None:

        import i10
        from i10 import async_request

        mock_client = AsyncMock()
        mock_client.request.return_value = (
            b"<html>unauthorized</html>",
            401,
            {"content-type": "text/html"},
        )

        original = i10.default_async_http_client
        i10.api_key = "test_key"
        i10.default_async_http_client = mock_client
        try:
            req = async_request.AsyncRequest[Dict[str, Any]](
                path="/emails",
                params={},
                verb="get",
            )
            with pytest.raises(I10Error) as ctx:
                await req.perform()

            err = ctx.value
            assert err.code == 401
            assert err.error_type == "application_error"
            assert "text/html" in err.message
        finally:
            i10.default_async_http_client = original

    async def test_async_json_error_uses_http_status_when_body_omits_status_code(
        self,
    ) -> None:
        import i10
        from i10 import async_request

        mock_client = AsyncMock()
        mock_client.request.return_value = (
            b'{"name":"validation_error","message":"Invalid event payload"}',
            422,
            {"content-type": "application/json"},
        )

        original = i10.default_async_http_client
        i10.api_key = "test_key"
        i10.default_async_http_client = mock_client
        try:
            req = async_request.AsyncRequest[Dict[str, Any]](
                path="/events/send",
                params={},
                verb="post",
            )
            with pytest.raises(ValidationError) as ctx:
                await req.perform()

            err = ctx.value
            assert err.code == 422
            assert err.error_type == "validation_error"
            assert err.message == "Invalid event payload"
        finally:
            i10.default_async_http_client = original
