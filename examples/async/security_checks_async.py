import asyncio
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")


async def main() -> None:
    checks: i10.SecurityChecks.ListResponse = (
        await i10.SecurityChecks.list_async()
    )
    for check in checks["data"]:
        print(f"{check['id']}: {check['status']} ({check['finding_count']} findings)")

    one: i10.SecurityChecks.GetResponse = await i10.SecurityChecks.get_async(
        "sdks.up_to_date"
    )
    print(f"{one['name']}: {one['description']}")

    findings: i10.SecurityChecks.ListFindingsResponse = (
        await i10.SecurityChecks.list_findings_async("sdks.up_to_date")
    )
    for finding in findings["data"]:
        print(f"{finding['object']}: {finding['name']}")

    recheck: i10.SecurityChecks.RecheckResponse = (
        await i10.SecurityChecks.recheck_async()
    )
    print(f"Recheck requested: {recheck['object']}")


if __name__ == "__main__":
    asyncio.run(main())
