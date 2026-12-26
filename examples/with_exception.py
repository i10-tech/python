import os

import i10
import i10.exceptions

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["invalid"],
    "subject": "hi",
    "html": "<strong>hello, world!</strong>",
}

try:
    email: i10.Emails.SendResponse = i10.Emails.send(params)
except i10.exceptions.I10Error as e:
    print(f"Error sending email: {e}")
