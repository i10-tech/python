# i10 Python SDK

Python library for the [i10](https://i10.tech) API.

Documentation: [https://docs.i10.tech](https://docs.i10.tech)

## Install

```bash
pip install i10-sdk
```

For async support via `httpx`:

```bash
pip install "i10-sdk[async]"
```

Requires Python 3.10 or later.

## Setup

Create an API key in the [i10 Console](https://dash.i10.tech) and assign it to `i10.api_key`, or set `I10_API_KEY` in your environment:

```py
import os
import i10

i10.api_key = os.environ["I10_API_KEY"]
```

## Usage

Send an email:

```py
import i10
from i10.exceptions import I10Error

params: i10.Emails.SendParams = {
    "from": "Acme <hello@example.com>",
    "to": ["ada@example.com"],
    "subject": "Hello world",
    "html": "<strong>It works.</strong>",
}

try:
    email = i10.Emails.send(params)
    print(email["id"])
except I10Error as error:
    print(f"Send failed ({error.code}): {error.message}")
```

Send a batch of emails:

```py
import i10

params: list[i10.Emails.SendParams] = [
    {
        "from": "Acme <hello@example.com>",
        "to": ["ada@example.com"],
        "subject": "Hello",
        "html": "<p>First email</p>",
    },
    {
        "from": "Acme <hello@example.com>",
        "to": ["grace@example.com"],
        "subject": "Hello",
        "html": "<p>Second email</p>",
    },
]

batch = i10.Batch.send(params)
print(batch["data"])
```

Send an email asynchronously (requires `pip install "i10-sdk[async]"`):

```py
import asyncio
import i10


async def main() -> None:
    params: i10.Emails.SendParams = {
        "from": "Acme <hello@example.com>",
        "to": ["ada@example.com"],
        "subject": "Hello world",
        "html": "<strong>It works.</strong>",
    }

    email = await i10.Emails.send_async(params)
    print(email["id"])


asyncio.run(main())
```

Verify a webhook signature:

```py
import os
import i10

event = i10.Webhooks.verify(
    {
        "payload": raw_body,
        "headers": {
            "id": request_headers["webhook-id"],
            "timestamp": request_headers["webhook-timestamp"],
            "signature": request_headers["webhook-signature"],
        },
        "webhook_secret": os.environ["I10_WEBHOOK_SECRET"],
    }
)
print(event["type"])
```

### Custom async client

To configure timeouts or reuse connections across async requests, set `i10.default_async_http_client`:

```py
import httpx
import i10


async def main() -> None:
    async with httpx.AsyncClient(timeout=60) as client:
        i10.default_async_http_client = i10.HTTPXClient(client=client)
        email = await i10.Emails.send_async(
            {
                "from": "Acme <hello@example.com>",
                "to": ["ada@example.com"],
                "subject": "Hello",
                "html": "<p>Reused connection</p>",
            }
        )
        print(email["id"])
```

## Configuration

| Environment variable | Module attribute            | Default                  |
| -------------------- | --------------------------- | ------------------------ |
| `I10_API_KEY`        | `i10.api_key`               | (required)               |
| `I10_API_URL`        | `i10.api_url`               | `https://api.i10.tech`   |
| -                    | `i10.default_http_client`   | `i10.RequestsClient()`   |
| -                    | `i10.default_async_http_client` | `i10.HTTPXClient()` (when `httpx` is installed) |

## Feature status

The API does not have every feature yet. These work today: emails, batches, domains, API keys, templates, webhooks, suppressions, logs and usage.

The SDK also has the methods for contacts, segments, topics, broadcasts, automations, events, inboxes, received emails, OAuth grants, security checks, domain claims, connect links and Forge. Until the API supports them, they return an error, usually `not_found`.

## Releasing

Change `__version__` in `i10/version.py`. When that reaches `main`, CI tests it and publishes it to PyPI.

## License

MIT License. See [LICENSE.md](./LICENSE.md).
