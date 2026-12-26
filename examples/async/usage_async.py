import asyncio
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


async def main() -> None:
    usage: i10.Usage.GetResponse = await i10.Usage.get_async()

    print(f"Daily emails used: {usage['emails']['daily']['used']}")
    print(f"Monthly emails used: {usage['emails']['monthly']['used']}")
    print(f"Contacts used: {usage['contacts']['used']}")
    print(
        f"Rate limit: {usage['rate_limit']['limit']} per {usage['rate_limit']['duration']}"
    )


if __name__ == "__main__":
    asyncio.run(main())
