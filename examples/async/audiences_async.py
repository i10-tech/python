import asyncio
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Set up async HTTP client


async def main() -> None:
    create_params: i10.Segments.CreateParams = {
        "name": "New Segment from Python SDK (Async)",
    }
    segment: i10.Segments.CreateSegmentResponse = await i10.Segments.create_async(
        create_params
    )
    print(f"Created segment: {segment['id']}")
    print(segment)

    seg: i10.Segment = await i10.Segments.get_async(segment["id"])
    print("Retrieved segment: ", seg)

    segments: i10.Segments.ListResponse = await i10.Segments.list_async()
    print("List of segments:", [s["id"] for s in segments["data"]])

    rmed: i10.Segments.RemoveSegmentResponse = await i10.Segments.remove_async(
        id=segment["id"]
    )
    print("Deleted segment")
    print(rmed)


if __name__ == "__main__":
    asyncio.run(main())
