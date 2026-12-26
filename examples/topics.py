import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


# Create a new topic
create_params: i10.Topics.CreateParams = {
    "name": "Weekly Newsletter",
    "default_subscription": "opt_in",
    "description": "Subscribe to our weekly newsletter for updates",
    "visibility": "public",
}

topic: i10.Topics.CreateTopicResponse = i10.Topics.create(create_params)
print(f"Created topic with ID: {topic['id']}")
print(topic)

# Retrieve the topic
retrieved: i10.Topic = i10.Topics.get(topic["id"])
print("\nRetrieved topic:")
print(retrieved)

# Update the topic
update_params: i10.Topics.UpdateParams = {
    "name": "Monthly Newsletter",
    "description": "Subscribe to our monthly newsletter for updates",
}

updated: i10.Topics.UpdateTopicResponse = i10.Topics.update(
    id=topic["id"], params=update_params
)
print(f"\nUpdated topic with ID: {updated['id']}")
print(updated)

# Retrieve the updated topic to see changes
updated_topic: i10.Topic = i10.Topics.get(topic["id"])
print("\nRetrieved updated topic:")
print(updated_topic)

# List all topics
list_response: i10.Topics.ListResponse = i10.Topics.list()
print("\nList of topics:")
print(f"Found {len(list_response['data'])} topics")
print(f"Has more topics: {list_response['has_more']}")
for t in list_response["data"]:
    print(f"  - {t['name']} ({t['id']}): {t['default_subscription']}")

# List topics with pagination parameters
print("\n--- Using pagination parameters ---")
if list_response["data"]:
    paginated_params: i10.Topics.ListParams = {
        "limit": 5,
        "after": list_response["data"][0]["id"],
    }
    paginated_topics: i10.Topics.ListResponse = i10.Topics.list(params=paginated_params)
    print(f"Retrieved {len(paginated_topics['data'])} topics with pagination")
    print(f"Has more topics: {paginated_topics['has_more']}")
else:
    print("No topics available for pagination example")

# Delete the topic
removed: i10.Topics.RemoveTopicResponse = i10.Topics.remove(id=topic["id"])
print(f"\nDeleted topic with ID: {removed['id']}")
print(f"Deleted: {removed['deleted']}")
print(removed)
