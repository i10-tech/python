import os
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

import requests

import i10
from i10.http_client import HTTPClient

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


# Define a custom HTTP client using the requests library with a higher timeout val
class CustomRequestsClient(HTTPClient):
    def __init__(self, timeout: int = 300):
        self.timeout = timeout

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, Any], List[Any]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Dict[str, str]]:
        print(f"[HTTP] {method.upper()} {url} with timeout={self.timeout}")
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=json if data is None and files is None else None,
                files=files,
                data=data,
                timeout=self.timeout,
            )
            return (
                response.content,
                response.status_code,
                dict(response.headers),
            )
        except requests.RequestException as e:
            raise RuntimeError(f"HTTP request failed: {e}") from e


# use the custom HTTP client with a longer timeout
i10.default_http_client = CustomRequestsClient(timeout=400)

params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "subject": "hi",
    "html": "<strong>hello, world!</strong>",
    "reply_to": "to@gmail.com",
    "bcc": "delivered@example.com",
    "cc": ["delivered@example.com"],
    "tags": [
        {"name": "tag1", "value": "tagvalue1"},
        {"name": "tag2", "value": "tagvalue2"},
    ],
}


email: i10.Emails.SendResponse = i10.Emails.send(params)
print(f"{email}")
