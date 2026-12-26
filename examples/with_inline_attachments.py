import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

f: bytes = open(
    os.path.join(os.path.dirname(__file__), "../resources/logo.png"),
    "rb",
).read()

# Send email with local inline attachment
local_attachment: i10.Attachment = {
    "filename": "logo.png",
    "content": list(f),
    "content_type": "image/png",
    # This is the content ID that will be used in the HTML to reference the image
    "content_id": "my-test-image",
}

local_params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "subject": "Local inline attachment test from i10's python SDK",
    "html": '<p>This email contains a local inline attachment: <img width=100 height=40 src="cid:my-test-image" /></p>',
    "attachments": [local_attachment],
}

local_email: i10.Emails.SendResponse = i10.Emails.send(local_params)
print("Sent email with local inline attachment")
print(local_email)

# Send email with remote inline attachment using content_id
remote_attachment: i10.RemoteAttachment = {
    "filename": "remote-logo.png",
    "path": "https://example.com/logo.png",
    "content_id": "my-test-image",
}

remote_params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "subject": "Remote inline attachment test from i10's python SDK",
    "html": '<p>This email contains a remote inline attachment: <img width=100 height=40 src="cid:my-test-image" /></p>',
    "attachments": [remote_attachment],
}

remote_email: i10.Emails.SendResponse = i10.Emails.send(remote_params)
print("Sent email with remote inline attachment")
print(remote_email)
