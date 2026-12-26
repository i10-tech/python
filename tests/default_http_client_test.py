from typing import Any, Dict, Mapping, Tuple, cast
from unittest import TestCase
from unittest.mock import create_autospec

import pytest

import i10
import i10.exceptions
from i10.exceptions import I10Error, RateLimitError
from i10.http_client import HTTPClient


class TestDefaultHttpClientUsage(TestCase):
    def setUp(self) -> None:
        i10.api_key = "i10_live_123"
        i10.default_http_client = cast(HTTPClient, None)

    def tearDown(self) -> None:
        i10.api_key = None
        i10.default_http_client = cast(HTTPClient, None)

    def test_default_http_client_called_with_correct_payload(self) -> None:
        mock_client = create_autospec(HTTPClient, instance=True)
        mock_client.name = "mock"
        mock_client.request.return_value = (
            b'{"id": "email_123"}',
            200,
            {"Content-Type": "application/json"},
        )

        i10.default_http_client = mock_client

        i10.Emails.send(
            {
                "from": "hello@example.com",
                "to": ["world@example.com"],
                "subject": "Hi!",
                "html": "<b>hi</b>",
            }
        )

        mock_client.request.assert_called_once()
        args, kwargs = mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert "/emails" in kwargs["url"]
        assert kwargs["json"]["subject"] == "Hi!"

    def test_perform_raises_i10_error_on_runtime_error(self) -> None:
        class RaisesClient(i10.http_client.HTTPClient):
            def request(
                self, *args: object, **kwargs: object
            ) -> Tuple[bytes, int, Mapping[str, str]]:
                raise RuntimeError("Connection broken")

        i10.default_http_client = RaisesClient()

        request: i10.Request[Dict[str, Any]] = i10.Request(
            path="/emails", params={}, verb="post"
        )

        with pytest.raises(i10.exceptions.I10Error) as exc:
            request.perform()

        assert "Connection broken" in str(exc.value)
        assert exc.value.error_type == "HttpClientError"


class RaisesClient(HTTPClient):
    def __init__(self, error: Exception) -> None:
        self.error = error

    def request(
        self, *args: object, **kwargs: object
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        raise self.error


@pytest.mark.parametrize(
    "error",
    [
        I10Error(
            code=403,
            error_type="restricted_api_key",
            message="This API key is restricted to only send emails.",
            suggested_action="Use a full-access API key.",
            headers={"x-request-id": "req_test"},
        ),
        RateLimitError(
            code=429,
            error_type="rate_limit_exceeded",
            message="Too many requests",
            headers={"retry-after": "30", "x-request-id": "req_test"},
        ),
    ],
)
def test_public_sync_call_preserves_custom_client_sdk_error(
    monkeypatch: pytest.MonkeyPatch, error: I10Error
) -> None:
    monkeypatch.setattr(i10, "default_http_client", RaisesClient(error))

    with pytest.raises(type(error)) as caught:
        i10.Emails.get("email_test")

    assert caught.value is error
    assert caught.value.code == error.code
    assert caught.value.error_type == error.error_type
    assert caught.value.headers == error.headers


def test_public_sync_call_wraps_custom_client_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        i10, "default_http_client", RaisesClient(RuntimeError("Connection broken"))
    )

    with pytest.raises(I10Error) as caught:
        i10.Emails.get("email_test")

    assert caught.value.code == 500
    assert caught.value.error_type == "HttpClientError"
    assert caught.value.message == "Connection broken"
