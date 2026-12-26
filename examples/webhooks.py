import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

events: List[i10.WebhookEvent] = ["email.sent", "email.delivered", "email.bounced"]

create_params: i10.Webhooks.CreateParams = {
    "endpoint": "https://webhook.example.com/handler",
    "events": events,
}
webhook: i10.Webhooks.CreateWebhookResponse = i10.Webhooks.create(params=create_params)
print(f"Created webhook: {webhook['id']}")
print(f"Signing secret: {webhook['signing_secret']}")
print(webhook)

retrieved: i10.Webhook = i10.Webhooks.get(webhook_id=webhook["id"])
print(f"Retrieved webhook: {retrieved['id']}")
print(f"Endpoint: {retrieved['endpoint']}")
print(f"Events: {retrieved['events']}")
print(f"Status: {retrieved['status']}")

update_params: i10.Webhooks.UpdateParams = {
    "webhook_id": webhook["id"],
    "endpoint": "https://new-webhook.example.com/handler",
    "events": ["email.sent", "email.delivered"],
    "status": "enabled",
}

updated_webhook: i10.Webhooks.UpdateWebhookResponse = i10.Webhooks.update(update_params)
print(f"Updated webhook: {updated_webhook['id']}")

webhooks: i10.Webhooks.ListResponse = i10.Webhooks.list()
print(f"Found {len(webhooks['data'])} webhooks")
print(f"Has more webhooks: {webhooks['has_more']}")
if not webhooks["data"]:
    print("No webhooks found")
for hook in webhooks["data"]:
    print(hook)

print("\n--- Using pagination parameters ---")
if webhooks["data"]:
    paginated_params: i10.Webhooks.ListParams = {
        "limit": 5,
        "after": webhooks["data"][0]["id"],
    }
    paginated_webhooks: i10.Webhooks.ListResponse = i10.Webhooks.list(
        params=paginated_params
    )
    print(f"Retrieved {len(paginated_webhooks['data'])} webhooks with pagination")
    print(f"Has more webhooks: {paginated_webhooks['has_more']}")
else:
    print("No webhooks available for pagination example")

webhook_events: i10.Webhooks.ListEventsResponse = i10.Webhooks.list_events(
    webhook["id"], {"limit": 10}
)
print(f"Found {len(webhook_events['data'])} webhook events")
print(f"Has more webhook events: {webhook_events['has_more']}")
if webhook_events["data"]:
    event_id = webhook_events["data"][0]["id"]
    webhook_event: i10.Webhooks.GetEventResponse = i10.Webhooks.get_event(
        webhook["id"], event_id
    )
    print(f"Retrieved webhook event: {webhook_event['id']}")

    replayed: i10.Webhooks.ReplayEventResponse = i10.Webhooks.replay_event(
        webhook["id"], event_id
    )
    print(f"Replayed webhook event: {replayed['id']}")

    attempts: i10.Webhooks.ListEventAttemptsResponse = i10.Webhooks.list_event_attempts(
        webhook["id"], event_id, {"limit": 10}
    )
    print(f"Found {len(attempts['data'])} delivery attempts")
    print(f"Has more delivery attempts: {attempts['has_more']}")
else:
    print("No webhook events available")

rotated: i10.Webhooks.RotateSigningSecretResponse = i10.Webhooks.rotate_signing_secret(
    webhook["id"]
)
print(f"Rotated signing secret: {rotated['signing_secret']}")

rm_webhook: i10.Webhooks.DeleteWebhookResponse = i10.Webhooks.remove(
    webhook_id=webhook["id"]
)
print(f"Deleted webhook: {rm_webhook['id']}")
print(f"Deleted: {rm_webhook['deleted']}")
print(rm_webhook)
