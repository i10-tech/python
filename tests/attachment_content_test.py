import asyncio
from typing import Any, Dict, Mapping, Optional, Tuple

import pytest

import i10

# flake8: noqa

HELLO = "aGVsbG8="


class Recorder(i10.HTTPClient):
    def __init__(self) -> None:
        self.sent: Any = None

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Any = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.sent = json
        return b'{"id":"1","data":[]}', 200, {"content-type": "application/json"}


class AsyncRecorder(i10.AsyncHTTPClient):
    def __init__(self) -> None:
        self.sent: Any = None

    async def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Any = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.sent = json
        return b'{"id":"1","data":[]}', 200, {"content-type": "application/json"}


def email(content: Any) -> Any:
    return {
        "from": "a@example.com",
        "to": "b@example.com",
        "subject": "s",
        "text": "t",
        "attachments": [
            {"filename": "a.txt", "content": content},
            {"path": "https://example.com/b.txt"},
        ],
    }


@pytest.mark.parametrize(
    "content", [list(b"hello"), b"hello", bytearray(b"hello"), HELLO]
)
def test_files_are_sent_as_base64(
    content: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    sync, other = Recorder(), AsyncRecorder()
    monkeypatch.setattr(i10, "api_key", "i10_live_123")
    monkeypatch.setattr(i10, "default_http_client", sync)
    monkeypatch.setattr(i10, "default_async_http_client", other)
    given = email(content)
    expected = email(HELLO)

    i10.Emails.send(given)
    assert sync.sent == expected
    i10.Batch.send([given])
    assert sync.sent == [expected]
    asyncio.run(i10.Emails.send_async(given))
    assert other.sent == expected
    asyncio.run(i10.Batch.send_async([given]))
    assert other.sent == [expected]
    # What the caller holds stays as it was.
    assert given == email(content)
