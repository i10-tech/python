import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

grants: i10.OAuthGrants.ListResponse = i10.OAuthGrants.list()
print(f"Found {len(grants['data'])} OAuth grants")
print(f"Has more grants: {grants['has_more']}")
if not grants["data"]:
    print("No OAuth grants found")
for grant in grants["data"]:
    print(grant["id"])
    print(grant["client_id"])
    print(grant["scopes"])
    print(grant["created_at"])
    print(grant["client"]["name"])

print("\n--- Using pagination parameters ---")
if grants["data"]:
    paginated_params: i10.OAuthGrants.ListParams = {
        "limit": 5,
        "after": grants["data"][0]["id"],
    }
    paginated_grants: i10.OAuthGrants.ListResponse = i10.OAuthGrants.list(
        params=paginated_params
    )
    print(f"Retrieved {len(paginated_grants['data'])} grants with pagination")
    print(f"Has more grants: {paginated_grants['has_more']}")
else:
    print("No OAuth grants available for pagination example")

oauth_grant_id = os.environ.get("OAUTH_GRANT_ID")
if oauth_grant_id:
    revoked: i10.OAuthGrants.RevokeOAuthGrantResponse = i10.OAuthGrants.revoke(
        oauth_grant_id=oauth_grant_id
    )
    print(f"Revoked OAuth grant: {revoked['id']}")
    print(f"Revoked at: {revoked['revoked_at']}")
    print(f"Revoked reason: {revoked['revoked_reason']}")
else:
    print("Set OAUTH_GRANT_ID to revoke a grant")
