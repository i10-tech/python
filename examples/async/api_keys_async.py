import asyncio
import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Set up async HTTP client


async def main() -> None:
    create_params: i10.ApiKeys.CreateParams = {
        "name": "example.com",
    }

    key = await i10.ApiKeys.create_async(params=create_params)
    print("Created new api key")
    print(f"Key id: {key['id']} and token: {key['token']}")

    update_params: i10.ApiKeys.UpdateParams = {
        "id": key["id"],
        "name": "renamed-example",
    }
    updated_key = await i10.ApiKeys.update_async(update_params)
    print(f"Updated api key: {updated_key['id']}")

    keys: i10.ApiKeys.ListResponse = await i10.ApiKeys.list_async()
    for k in keys["data"]:
        print(k["id"])
        print(k["name"])
        print(k["created_at"])

    await i10.ApiKeys.remove_async(api_key_id=key["id"])
    print(f"Removed api key: {key['id']}")


if __name__ == "__main__":
    asyncio.run(main())
