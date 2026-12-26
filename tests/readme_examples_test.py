import base64
import hmac
import json as json_lib
import os
import re
import time
from hashlib import sha256
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

import httpx

import i10
from i10.http_client import HTTPClient
from i10.http_client_async import AsyncHTTPClient

README_PATH = Path(__file__).resolve().parent.parent / "README.md"


class _FakeSyncClient(HTTPClient):
    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[Any, Any], List[Any]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        if url.endswith("/emails/batch"):
            payload: Dict[str, Any] = {"data": [{"id": "em_1"}, {"id": "em_2"}]}
        else:
            payload = {"id": "em_1"}
        return (
            json_lib.dumps(payload).encode("utf-8"),
            200,
            {"content-type": "application/json"},
        )


class _FakeAsyncClient(AsyncHTTPClient):
    async def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[Any, Any], List[Any]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        return (
            b'{"id": "em_async_1"}',
            200,
            {"content-type": "application/json"},
        )


def _extract_python_blocks(markdown: str) -> List[str]:
    return re.findall(r"```py(?:thon)?\n(.*?)```", markdown, flags=re.DOTALL)


def test_readme_python_examples_compile_and_run(monkeypatch: Any) -> None:
    readme = README_PATH.read_text(encoding="utf-8")
    blocks = _extract_python_blocks(readme)
    assert len(blocks) >= 5

    secret_bytes = b"readme-test-webhook-signing-key!"
    webhook_secret = "whsec_" + base64.b64encode(secret_bytes).decode("utf-8")
    raw_body = json_lib.dumps({"type": "email.sent", "data": {"email_id": "em_1"}})
    msg_id = "msg_readme_1"
    timestamp = str(int(time.time()))
    signed_content = f"{msg_id}.{timestamp}.{raw_body}".encode("utf-8")
    sig = base64.b64encode(
        hmac.new(secret_bytes, signed_content, sha256).digest()
    ).decode("utf-8")
    request_headers = {
        "webhook-id": msg_id,
        "webhook-timestamp": timestamp,
        "webhook-signature": f"v1,{sig}",
    }

    monkeypatch.setenv("I10_API_KEY", "i10_live_readme_test")
    monkeypatch.setenv("I10_WEBHOOK_SECRET", webhook_secret)
    monkeypatch.setattr(i10, "api_key", "i10_live_readme_test")
    monkeypatch.setattr(i10, "default_http_client", _FakeSyncClient())
    monkeypatch.setattr(i10, "default_async_http_client", _FakeAsyncClient())

    async def _fake_httpx_request(
        self: Any, *args: Any, **kwargs: Any
    ) -> httpx.Response:
        return httpx.Response(
            200,
            json={"id": "em_httpx_1"},
            headers={"content-type": "application/json"},
        )

    monkeypatch.setattr(httpx.AsyncClient, "request", _fake_httpx_request)

    for index, code in enumerate(blocks):
        compiled = compile(code, f"README.md#block-{index}", "exec")
        namespace: Dict[str, Any] = {
            "raw_body": raw_body,
            "request_headers": request_headers,
            "os": os,
        }
        exec(compiled, namespace)
        # If the block defines `main()` without calling `asyncio.run`, run it too.
        if "main" in namespace and "asyncio.run" not in code:
            import asyncio

            asyncio.run(namespace["main"]())
