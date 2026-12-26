import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

domain_id = os.environ.get("I10_DOMAIN_ID")
if not domain_id:
    raise EnvironmentError("I10_DOMAIN_ID is missing")

# Enable: activate Forge on an existing domain. Returns the full domain.
# custom_return_path is optional: when omitted, i10 picks a free DNS label.
# It is set once and cannot be changed afterwards. Enabling an
# already-migrated domain is idempotent and returns its current state.
enable_params: i10.Domains.Forge.EnableParams = {
    "id": domain_id,
    "custom_return_path": "forge",
}
domain: i10.Domain = i10.Domains.Forge.enable(enable_params)
print(f"Forge enabled on domain: {domain['id']}")
print(f"Domain status: {domain['status']}")

# Verify only the Forge record with the classic domain verify, scoped to
# Forge. Verification runs asynchronously; poll Domains.get for the state.
verify_params: i10.Domains.VerifyParams = {"scope": ["forge"]}
verified = i10.Domains.verify(domain_id=domain_id, params=verify_params)
print(f"Forge verification triggered for domain: {verified['id']}")
