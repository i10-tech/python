import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "subject": "hi",
    "html": "<strong>hello, scheduled email!</strong>",
    "scheduled_at": "2024-09-05T11:52:01.858Z",
}

# Throws a i10.exceptions.ValidationError
# when scheduled_at is not in ISO 8601 format.
#
# Here is an example on how to create a date in the ISO 8601 format:
# from datetime import datetime
# datetime.now().isoformat()
email: i10.Emails.SendResponse = i10.Emails.send(params)

print(f"Email scheduled: {email['id']}")

update_params: i10.Emails.UpdateParams = {
    "id": email["id"],
    "scheduled_at": "2024-09-07T11:52:01.858Z",
}

updated_email: i10.Emails.UpdateEmailResponse = i10.Emails.update(params=update_params)

print(f"Email updated: {updated_email['id']}")

cancel_resp: i10.Emails.CancelScheduledEmailResponse = i10.Emails.cancel(
    email_id=email["id"]
)

print(f"Email canceled: {cancel_resp['id']}")
