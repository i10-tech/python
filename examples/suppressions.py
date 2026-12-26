import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


# Add: stop delivering to an address.
add_params: i10.Suppressions.AddParams = {
    "email": "blocked@example.com",
}
added = i10.Suppressions.add(add_params)
print(f"Added suppression: {added['id']}")

# List: page through suppressions, optionally filtered by origin.
list_params: i10.Suppressions.ListParams = {
    "origin": "bounce",
    "limit": 10,
}
suppressions = i10.Suppressions.list(list_params)
print(f"Has more: {suppressions['has_more']}")
for suppression in suppressions["data"]:
    print(
        f"{suppression['email']} ({suppression['origin']}) "
        f"source_id={suppression['source_id']}"
    )

# Get: look up a suppression by ID or by email address.
found: i10.Suppression = i10.Suppressions.get("blocked@example.com")
print(f"Suppressed at: {found['created_at']}")

# Batch add: suppress up to 100 addresses in a single call.
batch_add_params: i10.Suppressions.Batch.AddParams = {
    "emails": ["one@example.com", "two@example.com"],
}
batch_added = i10.Suppressions.Batch.add(batch_add_params)
print(f"Batch added {len(batch_added['data'])} suppressions")

# Batch remove: pass either emails or ids, never both.
batch_remove_params: i10.Suppressions.Batch.RemoveParams = {
    "ids": [entry["id"] for entry in batch_added["data"]],
}
batch_removed = i10.Suppressions.Batch.remove(batch_remove_params)
print(f"Batch removed {len(batch_removed['data'])} suppressions")

# Remove: resume delivering to an address.
removed = i10.Suppressions.remove("blocked@example.com")
print(f"Removed suppression {removed['id']}: deleted={removed['deleted']}")
