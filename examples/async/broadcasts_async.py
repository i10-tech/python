import asyncio
import os
from typing import List

import i10
import i10.broadcasts

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Set up async HTTP client

# replace with some existing audience id
audience_id: str = "78b8d3bc-a55a-45a3-aee6-6ec0a5e13d7e"


async def main() -> None:
    create_params: i10.Broadcasts.CreateParams = {
        "audience_id": audience_id,
        "from": "onboarding@example.com",
        "subject": "Hello, world! (Async)",
        "html": "<p>Hello, world!</p>",
        "text": "Hello, world!",
        "reply_to": ["foo@example.com", "bar@example.com"],
        "name": "Hello, world! (Async)",
    }

    broadcast: i10.Broadcasts.CreateResponse = await i10.Broadcasts.create_async(
        create_params
    )
    print("Created broadcast !")
    print(broadcast)

    update_params: i10.Broadcasts.UpdateParams = {
        "broadcast_id": broadcast["id"],
        "html": "<p>Hello, world! Updated (Async)</p>",
        "text": "Hello, world! Updated (Async)",
        "name": "Hello, world! Updated (Async)",
    }

    updated_broadcast: i10.Broadcasts.UpdateResponse = (
        await i10.Broadcasts.update_async(update_params)
    )
    print("Updated broadcast!")
    print(updated_broadcast)

    send_params: i10.Broadcasts.SendParams = {
        "broadcast_id": broadcast["id"],
    }
    sent: i10.Broadcasts.SendResponse = await i10.Broadcasts.send_async(send_params)
    print("Sent broadcast !\n")
    print(sent)

    retrieved: i10.Broadcast = await i10.Broadcasts.get_async(id=broadcast["id"])
    print("retrieved broadcast !\n")
    print(retrieved)

    recipients_params: i10.Broadcasts.RecipientsParams = {
        "type": "delivered",
    }
    recipients: i10.Broadcasts.RecipientsResponse = (
        await i10.Broadcasts.recipients_async(broadcast["id"], recipients_params)
    )
    print("Broadcast recipients !\n")
    print(f"Found {len(recipients['data'])} recipients")
    print(f"Has more recipients: {recipients['has_more']}")

    if retrieved["status"] == "draft":
        removed: i10.Broadcasts.RemoveResponse = await i10.Broadcasts.remove_async(
            id=broadcast["id"]
        )
        print("Removed broadcast !\n")
        print(removed)
        print("\n")
    else:
        print("Broadcast is not in draft status, cannot remove it.\n")

    list_response: i10.Broadcasts.ListResponse = await i10.Broadcasts.list_async()
    print("List of broadcasts !\n")
    print(list_response)


if __name__ == "__main__":
    asyncio.run(main())
