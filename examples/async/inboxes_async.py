import asyncio
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


async def main() -> None:
    created: i10.Inboxes.CreateResponse = await i10.Inboxes.create_async(
        {"email_address": "support@acme.com", "name": "Customer Support"}
    )
    inbox_id = created["id"]
    print(f"Created inbox: {inbox_id}")

    inbox: i10.Inbox = await i10.Inboxes.get_async(inbox_id)
    print(f"Retrieved inbox: {inbox['email_address']}")

    label: i10.Inboxes.Labels.CreateResponse = await i10.Inboxes.Labels.create_async(
        {"inbox_id": inbox_id, "name": "Urgent", "color": "#E93D82"}
    )

    threads: i10.Inboxes.Threads.SearchResponse = (
        await i10.Inboxes.Threads.search_async(
            inbox_id, {"query": "refund", "folders": ["inbox"]}
        )
    )
    print(f"Found {len(threads['data'])} matching threads")

    if threads["data"]:
        thread_id = threads["data"][0]["id"]
        await i10.Inboxes.Threads.Labels.add_async(
            {"inbox_id": inbox_id, "thread_id": thread_id, "labels": [label["id"]]}
        )
        emails: i10.Inboxes.Threads.Emails.ListResponse = (
            await i10.Inboxes.Threads.Emails.list_async(inbox_id, thread_id)
        )
        reply: i10.Inboxes.Threads.Emails.ReplyResponse = (
            await i10.Inboxes.Threads.Emails.reply_async(
                {
                    "inbox_id": inbox_id,
                    "thread_id": thread_id,
                    "email_id": emails["data"][0]["id"],
                    "text": "Thanks, we are on it.",
                }
            )
        )
        print(f"Sent reply: {reply['id']}")

    draft: i10.Inboxes.Drafts.CreateResponse = await i10.Inboxes.Drafts.create_async(
        {"inbox_id": inbox_id, "to": "ada@example.org", "text": "Hello"}
    )
    sent: i10.Inboxes.Drafts.SendResponse = await i10.Inboxes.Drafts.send_async(
        inbox_id, draft["id"]
    )
    print(f"Sent draft as email: {sent['id']}")

    await i10.Inboxes.Labels.remove_async(inbox_id, label["id"])
    await i10.Inboxes.remove_async(inbox_id)


if __name__ == "__main__":
    asyncio.run(main())
