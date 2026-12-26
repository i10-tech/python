import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

print("Step 1: Creating template variables...")
variables: List[i10.Variable] = [
    {
        "key": "NAME",
        "type": "string",
        "fallback_value": "user",
    },
    {
        "key": "AGE",
        "type": "number",
        "fallback_value": 25,
    },
]

print("Step 2: Creating a new template...")
create_params: i10.Templates.CreateParams = {
    "name": "user-welcome-template",
    "subject": "Welcome to our platform!",
    "html": """
    <html>
        <body>
            <h1>Welcome, {{{NAME}}}!</h1>
            <p>Thank you for joining us. Your age is {{{AGE}}}.</p>
        </body>
    </html>
    """,
    "variables": variables,
}

template: i10.Templates.CreateResponse = i10.Templates.create(create_params)
print(f"Created template: {template['id']}")

print("Publishing the template...")
published: i10.Templates.PublishResponse = i10.Templates.publish(template["id"])
print(f"Published template: {published['id']}")

# Create the template configuration with variables
email_template: i10.EmailTemplate = {
    "id": template["id"],
    "variables": {
        "NAME": "John Doe",
        "AGE": 30,
    },
}

# Send the email with the template
send_params: i10.Emails.SendParams = {
    "from": "onboarding@example.com",
    "to": ["delivered@example.com"],
    "template": email_template,
}

email: i10.Emails.SendResponse = i10.Emails.send(send_params)
print(f"✓ Sent email using template: {email['id']}")

sent_email: i10.Email = i10.Emails.get(email["id"])
print(f"✓ Retrieved email: {sent_email['id']}")
print(f"  From: {sent_email['from']}")
print(f"  To: {sent_email['to']}")
print(f"  Subject: {sent_email.get('subject', 'N/A')}")

print("Cleaning up - removing the template...")
removed: i10.Templates.RemoveResponse = i10.Templates.remove(template["id"])
print(f"Deleted template: {removed['id']}, deleted={removed['deleted']}")
