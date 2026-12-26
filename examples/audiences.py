import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


create_params: i10.Audiences.CreateParams = {
    "name": "New Audience from Python SDK",
}
audience: i10.Audiences.CreateAudienceResponse = i10.Audiences.create(create_params)
print(f"Created audience: {audience['id']}")
print(audience)

aud: i10.Audience = i10.Audiences.get(audience["id"])
print("Retrieved audience: ", aud)

audiences: i10.Audiences.ListResponse = i10.Audiences.list()
print("List of audiences:", [a["id"] for a in audiences["data"]])
print(f"Has more audiences: {audiences['has_more']}")

print("\n--- Using pagination parameters ---")
if audiences["data"]:
    paginated_params: i10.Audiences.ListParams = {
        "limit": 5,
        "after": audiences["data"][0]["id"],
    }
    paginated_audiences: i10.Audiences.ListResponse = i10.Audiences.list(
        params=paginated_params
    )
    print(f"Retrieved {len(paginated_audiences['data'])} audiences with pagination")
    print(f"Has more audiences: {paginated_audiences['has_more']}")
else:
    print("No audiences available for pagination example")

rmed: i10.Audiences.RemoveAudienceResponse = i10.Audiences.remove(id=audience["id"])
print(f"Deleted audience with ID: {audience['id']}")
print(rmed)
