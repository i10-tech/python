import asyncio
import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Set up async HTTP client


async def main() -> None:
    create_params: i10.Domains.CreateParams = {
        "name": "example.com",
        "region": "us-east-1",
        "custom_return_path": "outbound",
        "tls": "enforced",
        "capabilities": {"sending": "enabled", "receiving": "enabled"},
    }
    domain: i10.Domains.CreateDomainResponse = await i10.Domains.create_async(
        params=create_params
    )
    print(domain)
    print(f"Capabilities: {domain['capabilities']}")

    retrieved: i10.Domain = await i10.Domains.get_async(domain_id=domain["id"])
    if retrieved["records"] is not None:
        for record in retrieved["records"]:
            print(record)

    update_params: i10.Domains.UpdateParams = {
        "id": domain["id"],
        "open_tracking": True,
        "click_tracking": True,
        "tls": "enforced",
    }

    updated_domain: i10.Domains.UpdateDomainResponse = await i10.Domains.update_async(
        update_params
    )
    print(f"Updated domain: {updated_domain['id']}")

    domains: i10.Domains.ListResponse = await i10.Domains.list_async()
    if not domains:
        print("No domains found")
    for d in domains["data"]:
        print(d)

    connect_link: i10.Domains.GetConnectLinkResponse = (
        await i10.Domains.get_connect_link_async(domain_id=domain["id"])
    )
    if connect_link["supported"]:
        print(f"Set up DNS records at {connect_link['dns_provider']}:")
        for link in connect_link["links"]:
            print(f"{link['purpose']}: {link['url']}")
    else:
        print("The DNS provider does not support Domain Connect")

    verified_domain: i10.Domains.VerifyDomainResponse = await i10.Domains.verify_async(
        domain_id=domain["id"]
    )
    print("Verification requested")
    print(verified_domain)

    rm_domain: i10.Domains.RemoveDomainResponse = await i10.Domains.remove_async(
        domain_id=domain["id"]
    )
    print(rm_domain)


if __name__ == "__main__":
    asyncio.run(main())
