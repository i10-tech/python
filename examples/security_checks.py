import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

checks: i10.SecurityChecks.ListResponse = i10.SecurityChecks.list()
for check in checks["data"]:
    print(f"{check['id']}: {check['status']} ({check['finding_count']} findings)")

one: i10.SecurityChecks.GetResponse = i10.SecurityChecks.get(
    "sdks.up_to_date"
)
print(f"{one['name']}: {one['description']}")

findings: i10.SecurityChecks.ListFindingsResponse = (
    i10.SecurityChecks.list_findings("sdks.up_to_date")
)
for finding in findings["data"]:
    print(f"{finding['object']}: {finding['name']}")

recheck: i10.SecurityChecks.RecheckResponse = i10.SecurityChecks.recheck()
print(f"Recheck requested: {recheck['object']}")
