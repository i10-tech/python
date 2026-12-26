import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

usage: i10.Usage.GetResponse = i10.Usage.get()

print(f"Daily emails used: {usage['emails']['daily']['used']}")
print(f"Monthly emails used: {usage['emails']['monthly']['used']}")
print(f"Contacts used: {usage['contacts']['used']}")
print(
    f"Rate limit: {usage['rate_limit']['limit']} per {usage['rate_limit']['duration']}"
)
