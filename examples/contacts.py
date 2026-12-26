import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# replace with some audience id
audience_id: str = "ca4e37c5-a82a-4199-a3b8-bf912a6472aa"

create_params: i10.Contacts.CreateParams = {
    "audience_id": audience_id,
    "email": "sw@exmple.com",
    "first_name": "Steve",
    "last_name": "Wozniak",
    "unsubscribed": False,
}

contact: i10.Contacts.CreateContactResponse = i10.Contacts.create(create_params)
print("Created contact with ID: {}".format(contact["id"]))
print(contact)

update_params: i10.Contacts.UpdateParams = {
    "audience_id": audience_id,
    "id": contact["id"],
    "unsubscribed": False,
    "first_name": "Steve",
}

updated: i10.Contacts.UpdateContactResponse = i10.Contacts.update(update_params)
print("updated contact with ID: {}".format(updated["id"]))
print(updated)

cont_by_id: i10.Contact = i10.Contacts.get(id=contact["id"], audience_id=audience_id)
print("Retrieved contact by ID")
print(cont_by_id)

cont_by_email: i10.Contact = i10.Contacts.get(
    email="sw@exmple.com", audience_id=audience_id
)
print("Retrieved contact by Email")
print(cont_by_email)

contacts: i10.Contacts.ListResponse = i10.Contacts.list(audience_id=audience_id)
print("List of contacts")
print(f"Found {len(contacts['data'])} contacts")
print(f"Has more contacts: {contacts['has_more']}")
for c in contacts["data"]:
    print(c)

print("\n--- Using pagination parameters ---")
if contacts["data"]:
    paginated_params: i10.Contacts.ListParams = {
        "limit": 2,
        "after": contacts["data"][0]["id"],
    }
    paginated_contacts: i10.Contacts.ListResponse = i10.Contacts.list(
        audience_id=audience_id, params=paginated_params
    )
    print(f"Retrieved {len(paginated_contacts['data'])} contacts with pagination")
    print(f"Has more contacts: {paginated_contacts['has_more']}")
else:
    print("No contacts available for pagination example")

print("\n--- Contact Topics Examples ---")

print("\nCreating a topic...")
topic_create_params: i10.Topics.CreateParams = {
    "name": "Product Updates",
    "default_subscription": "opt_in",
    "description": "Latest product updates and features",
}
created_topic: i10.Topics.CreateTopicResponse = i10.Topics.create(topic_create_params)
print(f"Created topic with ID: {created_topic['id']}")

topic_create_params_2: i10.Topics.CreateParams = {
    "name": "Newsletter",
    "default_subscription": "opt_out",
    "description": "Weekly newsletter",
}
created_topic_2: i10.Topics.CreateTopicResponse = i10.Topics.create(
    topic_create_params_2
)
print(f"Created topic with ID: {created_topic_2['id']}")

print("\nListing topics for contact by ID...")
topics_response: i10.ContactsTopics.ListResponse = i10.Contacts.Topics.list(
    contact_id=contact["id"]
)
print(f"Found {len(topics_response['data'])} topics for contact")
for topic in topics_response["data"]:
    print(f"  - {topic['name']}: {topic['subscription']}")

print("\nListing topics for contact by email...")
topics_by_email: i10.ContactsTopics.ListResponse = i10.Contacts.Topics.list(
    email="sw@exmple.com"
)
print(f"Found {len(topics_by_email['data'])} topics for contact")

# Update topic subscriptions for a contact by ID
print("\nUpdating topic subscriptions by contact ID...")
update_topics_params: i10.ContactsTopics.UpdateParams = {
    "id": contact["id"],
    "topics": [
        {"id": created_topic["id"], "subscription": "opt_in"},
        {"id": created_topic_2["id"], "subscription": "opt_out"},
    ],
}
update_topics_response: i10.ContactsTopics.UpdateResponse = i10.Contacts.Topics.update(
    update_topics_params
)
print(f"Updated topics for contact: {update_topics_response['id']}")

# Update topic subscriptions for a contact by email
print("\nUpdating topic subscriptions by contact email...")
update_topics_by_email: i10.ContactsTopics.UpdateParams = {
    "email": "sw@exmple.com",
    "topics": [
        {"id": created_topic["id"], "subscription": "opt_in"},
        {"id": created_topic_2["id"], "subscription": "opt_in"},
    ],
}
update_by_email_response: i10.ContactsTopics.UpdateResponse = (
    i10.Contacts.Topics.update(update_topics_by_email)
)
print(f"Updated topics for contact by email: {update_by_email_response['id']}")

# List topics again to see the updates
print("\nListing topics after updates...")
updated_topics: i10.ContactsTopics.ListResponse = i10.Contacts.Topics.list(
    contact_id=contact["id"]
)
for topic in updated_topics["data"]:
    print(f"  - {topic['name']}: {topic['subscription']}")

# Clean up: remove the topics we created
print("\nCleaning up topics...")
i10.Topics.remove(created_topic["id"])
i10.Topics.remove(created_topic_2["id"])
print("Topics removed")

# remove by email
rmed: i10.Contacts.RemoveContactResponse = i10.Contacts.remove(
    audience_id=audience_id, email=cont_by_email["email"]
)

# remove by id
# rmed: i10.Contacts.RemoveContactResponse = i10.Contacts.remove(audience_id=audience_id, id=cont["id"])

print(f"Removed contact with ID: {rmed['contact']}")
print(rmed)
