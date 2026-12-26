import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

create_params: i10.Inboxes.CreateParams = {
    "email_address": "support@acme.com",
    "name": "Customer Support",
    "from_name": "Ada from Support",
}
created: i10.Inboxes.CreateResponse = i10.Inboxes.create(create_params)
inbox_id = created["id"]
print(f"Created inbox: {inbox_id}")

inbox: i10.Inbox = i10.Inboxes.get("support@acme.com")
print(f"Retrieved inbox {inbox['email_address']} with {inbox['unread']} unread threads")

inboxes: i10.Inboxes.ListResponse = i10.Inboxes.list({"limit": 10})
print(f"Found {len(inboxes['data'])} inboxes")

update_params: i10.Inboxes.UpdateParams = {"id": inbox_id, "name": "Support"}
i10.Inboxes.update(update_params)

agent: i10.InboxAgentSettings = i10.Inboxes.Agent.get(inbox_id)
print(f"Agent actions: {agent['actions']}")
agent_params: i10.Inboxes.Agent.UpdateParams = {
    "inbox_id": inbox_id,
    "tone": "concise_casual",
    "actions": ["draft_reply", "add_labels"],
}
i10.Inboxes.Agent.update(agent_params)

label_params: i10.Inboxes.Labels.CreateParams = {
    "inbox_id": inbox_id,
    "name": "Urgent",
    "color": "#E93D82",
}
label: i10.Inboxes.Labels.CreateResponse = i10.Inboxes.Labels.create(label_params)
label_update: i10.Inboxes.Labels.UpdateParams = {
    "inbox_id": inbox_id,
    "id": label["id"],
    "color": "#F76B15",
}
i10.Inboxes.Labels.update(label_update)
labels: i10.Inboxes.Labels.ListResponse = i10.Inboxes.Labels.list(inbox_id)
print(f"Found {len(labels['data'])} labels")

threads: i10.Inboxes.Threads.ListResponse = i10.Inboxes.Threads.list(
    inbox_id, {"folders": ["inbox", "sent"], "read": False, "limit": 10}
)
print(f"Found {len(threads['data'])} unread threads")

search_params: i10.Inboxes.Threads.SearchParams = {
    "query": "refund",
    "has_attachment": False,
}
results: i10.Inboxes.Threads.SearchResponse = i10.Inboxes.Threads.search(
    inbox_id, search_params
)
for result in results["data"]:
    print(f"{result['subject']}: matched email {result['matched_email_id']}")

if threads["data"]:
    thread_id = threads["data"][0]["id"]
    thread: i10.InboxThreadSummary = i10.Inboxes.Threads.get(inbox_id, thread_id)
    print(f"Thread {thread['id']} is in {thread['folder']}")

    thread_update: i10.Inboxes.Threads.UpdateParams = {
        "inbox_id": inbox_id,
        "id": thread_id,
        "read": True,
    }
    i10.Inboxes.Threads.update(thread_update)

    add_labels: i10.Inboxes.Threads.Labels.AddParams = {
        "inbox_id": inbox_id,
        "thread_id": thread_id,
        "labels": [label["id"]],
    }
    thread_labels: i10.Inboxes.Threads.Labels.ListResponse = (
        i10.Inboxes.Threads.Labels.add(add_labels)
    )
    print(f"Thread has {len(thread_labels['data'])} labels")
    i10.Inboxes.Threads.Labels.remove(inbox_id, thread_id, label["id"])

    emails: i10.Inboxes.Threads.Emails.ListResponse = i10.Inboxes.Threads.Emails.list(
        inbox_id, thread_id
    )
    email_id = emails["data"][0]["id"]
    email: i10.InboxThreadEmail = i10.Inboxes.Threads.Emails.get(
        inbox_id, thread_id, email_id
    )
    print(f"First email from {email['from']}: {email['subject']}")

    reply_params: i10.Inboxes.Threads.Emails.ReplyParams = {
        "inbox_id": inbox_id,
        "thread_id": thread_id,
        "email_id": email_id,
        "text": "Thanks, we are on it.",
        "attachments": [{"filename": "note.txt", "content": "VGhhbmtzIQ=="}],
    }
    reply: i10.Inboxes.Threads.Emails.ReplyResponse = i10.Inboxes.Threads.Emails.reply(
        reply_params
    )
    print(f"Sent reply: {reply['id']}")

    forward_params: i10.Inboxes.Threads.Emails.ForwardParams = {
        "inbox_id": inbox_id,
        "thread_id": thread_id,
        "email_id": email_id,
        "to": ["colleague@example.org"],
        "text": "Flagging this for you.",
    }
    forward: i10.Inboxes.Threads.Emails.ForwardResponse = (
        i10.Inboxes.Threads.Emails.forward(forward_params)
    )
    print(f"Sent forward: {forward['id']}")

    i10.Inboxes.Threads.remove(inbox_id, thread_id)

draft_params: i10.Inboxes.Drafts.CreateParams = {
    "inbox_id": inbox_id,
    "to": ["ada@example.org"],
    "subject": "Refund for order 1041",
    "text": "Refund issued for order 1041.",
    "attachments": [
        {
            "content": "UmVmdW5kIHJlY2VpcHQ=",
            "filename": "receipt.txt",
            "content_type": "text/plain",
        },
        {
            "path": "https://example.com/invoice.pdf",
            "filename": "invoice.pdf",
        },
    ],
}
draft: i10.Inboxes.Drafts.CreateResponse = i10.Inboxes.Drafts.create(draft_params)
draft_update: i10.Inboxes.Drafts.UpdateParams = {
    "inbox_id": inbox_id,
    "id": draft["id"],
    "html": "<p>Refund issued for order 1041.</p>",
}
updated: i10.Inboxes.Drafts.UpdateResponse = i10.Inboxes.Drafts.update(draft_update)
updated_draft: i10.InboxDraft = i10.Inboxes.Drafts.get(inbox_id, updated["id"])
print(f"Draft {updated_draft['id']} is a {updated_draft['type']} draft")
print(f"Draft attachments: {[a['filename'] for a in updated_draft['attachments']]}")

drafts: i10.Inboxes.Drafts.ListResponse = i10.Inboxes.Drafts.list(inbox_id)
print(f"Found {len(drafts['data'])} drafts")

send_options: i10.Inboxes.Drafts.SendOptions = {
    "idempotency_key": f"send-draft-{draft['id']}",
}
send_params: i10.Inboxes.Drafts.SendParams = {
    "headers": {"X-Ticket-Id": "4821"},
}
sent: i10.Inboxes.Drafts.SendResponse = i10.Inboxes.Drafts.send(
    inbox_id, draft["id"], send_params, send_options
)
print(f"Sent draft as email: {sent['id']}")

i10.Inboxes.Labels.remove(inbox_id, label["id"])
removed: i10.Inboxes.RemoveResponse = i10.Inboxes.remove(inbox_id)
print(f"Removed inbox: {removed['deleted']}")
