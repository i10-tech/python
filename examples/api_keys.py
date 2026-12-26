import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

create_params: i10.ApiKeys.CreateParams = {
    "name": "example.com",
}

created_key: i10.ApiKeys.CreateApiKeyResponse = i10.ApiKeys.create(params=create_params)
print("Created new api key")
print(f"Key id: {created_key['id']} and token: {created_key['token']}")

update_params: i10.ApiKeys.UpdateParams = {
    "id": created_key["id"],
    "name": "renamed-example",
}
updated_key: i10.ApiKeys.UpdateApiKeyResponse = i10.ApiKeys.update(update_params)
print(f"Updated api key: {updated_key['id']}")

keys: i10.ApiKeys.ListResponse = i10.ApiKeys.list()
for key in keys["data"]:
    print(key["id"])
    print(key["name"])
    print(key["created_at"])

print("\n--- Using pagination parameters ---")
if keys["data"]:
    paginated_params: i10.ApiKeys.ListParams = {
        "limit": 8,
        "after": keys["data"][0]["id"],
    }
    paginated_keys: i10.ApiKeys.ListResponse = i10.ApiKeys.list(params=paginated_params)
    print(f"Retrieved {len(paginated_keys['data'])} keys with pagination")
    print(f"Has more keys: {paginated_keys['has_more']}")
else:
    print("No keys available for pagination example")

i10.ApiKeys.remove(api_key_id=created_key["id"])
