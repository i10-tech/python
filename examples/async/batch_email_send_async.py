import asyncio
import os
from typing import List

import i10
import i10.exceptions

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Set up async HTTP client


async def main() -> None:
    params: List[i10.Emails.SendParams] = [
        {
            "from": "onboarding@example.com",
            "to": ["delivered@example.com"],
            "subject": "hey",
            "html": "<strong>hello, world!</strong>",
        },
        {
            "from": "onboarding@example.com",
            "to": ["delivered@example.com"],
            "subject": "hello",
            "html": "<strong>hello, world!</strong>",
        },
    ]

    try:
        # Send batch emails
        print("sending without idempotency_key")
        emails: i10.Batch.SendResponse = await i10.Batch.send_async(params)
        for email in emails["data"]:
            print(f"Email id: {email['id']}")
    except i10.exceptions.I10Error as err:
        print("Failed to send batch emails")
        print(f"Error: {err}")
        exit(1)

    try:
        # Send batch emails with idempotency_key
        print("sending with idempotency_key")

        options: i10.Batch.SendOptions = {
            "idempotency_key": "af477dc78aa9fa91fff3b8c0d4a2e1a5",
        }

        e: i10.Batch.SendResponse = await i10.Batch.send_async(params, options=options)
        for email in e["data"]:
            print(f"Email id: {email['id']}")
    except i10.exceptions.I10Error as err:
        print("Failed to send batch emails")
        print(f"Error: {err}")
        exit(1)


if __name__ == "__main__":
    asyncio.run(main())
