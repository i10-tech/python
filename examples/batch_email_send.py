import os
from typing import List

import i10
import i10.exceptions

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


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
    emails: i10.Batch.SendResponse = i10.Batch.send(params)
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

    e: i10.Batch.SendResponse = i10.Batch.send(params, options=options)
    for email in e["data"]:
        print(f"Email id: {email['id']}")
except i10.exceptions.I10Error as err:
    print("Failed to send batch emails")
    print(f"Error: {err}")
    exit(1)

try:
    # Send batch emails with permissive validation mode
    print("sending with permissive validation mode")

    # Example with some invalid emails to demonstrate error handling
    mixed_params: List[i10.Emails.SendParams] = [
        {
            "from": "onboarding@example.com",
            "to": ["delivered@example.com"],
            "subject": "Valid email",
            "html": "<strong>This should work!</strong>",
        },
        {
            "from": "onboarding@example.com",
            "to": [],  # Invalid - empty to field
            "subject": "Invalid email",
            "html": "<strong>This should fail!</strong>",
        },
    ]

    options_permissive: i10.Batch.SendOptions = {
        "batch_validation": "permissive",
    }

    result: i10.Batch.SendResponse = i10.Batch.send(
        mixed_params, options=options_permissive
    )

    print(f"Successfully sent {len(result['data'])} emails:")
    for email in result["data"]:
        print(f"  Email id: {email['id']}")

    if "errors" in result and result["errors"]:
        print(f"Validation errors for {len(result['errors'])} emails:")
        for error in result["errors"]:
            print(f"  Index {error['index']}: {error['message']}")

except i10.exceptions.I10Error as err:
    print("Failed to send batch emails")
    print(f"Error: {err}")
    exit(1)
