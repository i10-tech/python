import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# replace with some existing audience id
audience_id: str = "78b8d3bc-a55a-45a3-aee6-6ec0a5e13d7e"

create_params: i10.Broadcasts.CreateParams = {
    "audience_id": audience_id,
    "from": "onboarding@example.com",
    "subject": "Hello, world!",
    "html": "<p>Hello, world!</p>",
    "text": "Hello, world!",
    "reply_to": ["foo@example.com", "bar@example.com"],
    "name": "Hello, world!",
}

broadcast: i10.Broadcasts.CreateResponse = i10.Broadcasts.create(create_params)
print("Created broadcast with ID: {}".format(broadcast["id"]))
print(broadcast)

update_params: i10.Broadcasts.UpdateParams = {
    "broadcast_id": broadcast["id"],
    "html": "<p>Hello, world! Updated</p>",
    "text": "Hello, world! Updated",
    "name": "Hello, world! Updated",
}

updated_broadcast: i10.Broadcasts.UpdateResponse = i10.Broadcasts.update(update_params)
print("Updated broadcast!")
print(updated_broadcast)

duplicated: i10.Broadcasts.DuplicateResponse = i10.Broadcasts.duplicate(
    id=broadcast["id"]
)
print("Duplicated broadcast with ID: {}".format(duplicated["id"]))
print(duplicated)
i10.Broadcasts.remove(id=duplicated["id"])
print("Removed the duplicate!")

send_params: i10.Broadcasts.SendParams = {
    "broadcast_id": broadcast["id"],
}
sent: i10.Broadcasts.SendResponse = i10.Broadcasts.send(send_params)
print("Sent broadcast !\n")
print(sent)

retrieved: i10.Broadcast = i10.Broadcasts.get(id=broadcast["id"])
print("retrieved broadcast !\n")
print(retrieved)

recipients_params: i10.Broadcasts.RecipientsParams = {
    "type": "delivered",
}
recipients: i10.Broadcasts.RecipientsResponse = i10.Broadcasts.recipients(
    broadcast["id"], recipients_params
)
print("Broadcast recipients !\n")
print(f"Found {len(recipients['data'])} recipients")
print(f"Has more recipients: {recipients['has_more']}")

if retrieved["status"] == "draft":
    removed: i10.Broadcasts.RemoveResponse = i10.Broadcasts.remove(id=broadcast["id"])
    print("Removed broadcast !\n")
    print(removed)
    print("\n")
else:
    print("Broadcast is not in draft status, cannot remove it.\n")

list_response: i10.Broadcasts.ListResponse = i10.Broadcasts.list()
print("List of broadcasts !\n")
print(f"Found {len(list_response['data'])} broadcasts")
print(f"Has more broadcasts: {list_response['has_more']}")

print("\n--- Using pagination parameters ---")
if list_response["data"]:
    paginated_params: i10.Broadcasts.ListParams = {
        "limit": 3,
        "after": list_response["data"][0]["id"],
    }
    paginated_broadcasts: i10.Broadcasts.ListResponse = i10.Broadcasts.list(
        params=paginated_params
    )
    print(f"Retrieved {len(paginated_broadcasts['data'])} broadcasts with pagination")
    print(f"Has more broadcasts: {paginated_broadcasts['has_more']}")
else:
    print("No broadcasts available for pagination example")

print("\n--- Clicked links ---")
clicked_links: i10.Broadcasts.ListClickedLinksResponse = i10.Broadcasts.clicked_links(
    id=broadcast["id"]
)
print(f"Found {len(clicked_links['data'])} clicked links")
print(f"Has more clicked links: {clicked_links['has_more']}")
for link in clicked_links["data"]:
    print(f"{link['url']}: {link['clicks']} clicks, {link['unique_clicks']} unique")
