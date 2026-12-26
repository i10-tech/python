import base64
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Read file
f = open(
    os.path.join(os.path.dirname(__file__), "../resources/index.html"), "rb"
).read()

# Read file bytes as a base64 string
b64: bytes = base64.b64encode(f)
b64_str: str = b64.decode("utf-8")

# Create attachment object from base64 string
b64_attachment: i10.Attachment = {"filename": "file.html", "content": b64_str}

# Email params
params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "subject": "hello with base64 attachments",
    "html": "<strong>hello, world!</strong>",
    "attachments": [b64_attachment],
}

# Send email
email: i10.Emails.SendResponse = i10.Emails.send(params)
print("Sent email with base64 string attachment")
print("Email ID: ", email["id"])
