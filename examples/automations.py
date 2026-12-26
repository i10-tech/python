import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Create and publish a template to use in the automation
print("--- Create and publish template ---")
tpl: i10.Templates.CreateResponse = i10.Templates.create(
    {
        "name": "welcome-email",
        "subject": "Welcome!",
        "html": "<strong>Welcome to our service!</strong>",
    }
)
i10.Templates.publish(tpl["id"])
print(f"Template: {tpl['id']}")

# --- Create a simple automation (trigger → send_email) ---
print("\n--- Create automation ---")
simple: i10.Automations.CreateResponse = i10.Automations.create(
    {
        "name": "Welcome Flow",
        "status": "disabled",
        "steps": [
            {
                "key": "trigger_1",
                "type": "trigger",
                "config": {"event_name": "user.created"},
            },
            {
                "key": "send_1",
                "type": "send_email",
                "config": {"template": {"id": tpl["id"]}},
            },
        ],
        "connections": [
            {"from": "trigger_1", "to": "send_1"},
        ],
    }
)
automation_id = simple["id"]
print(f"Created automation: {automation_id}")

# --- Get automation ---
print("\n--- Get automation ---")
automation: i10.Automation = i10.Automations.get(automation_id)
print(f"Name: {automation['name']}, status: {automation['status']}")
for step in automation["steps"]:
    print(f"  Step key={step['key']} type={step['type']}")
for conn in automation["connections"]:
    print(f"  Connection: {conn['from']} -> {conn['to']}")

# --- Update automation ---
print("\n--- Update automation ---")
updated: i10.Automations.UpdateResponse = i10.Automations.update(
    {
        "automation_id": automation_id,
        "status": "enabled",
    }
)
print(f"Updated: {updated['id']}")

# --- List automations ---
print("\n--- List automations ---")
list_resp: i10.Automations.ListResponse = i10.Automations.list()
print(f"Total: {len(list_resp['data'])}, has_more: {list_resp['has_more']}")

list_enabled: i10.Automations.ListResponse = i10.Automations.list(
    params={"status": "enabled", "limit": 10}
)
print(f"Enabled: {len(list_enabled['data'])}")

# --- Stop automation ---
print("\n--- Stop automation ---")
stopped: i10.Automations.StopResponse = i10.Automations.stop(automation_id)
print(f"Stopped: {stopped['id']}, status: {stopped['status']}")

# --- List runs ---
print("\n--- List runs ---")
runs: i10.Automations.Runs.ListResponse = i10.Automations.Runs.list(automation_id)
print(f"Total runs: {len(runs['data'])}")
if runs["data"]:
    run_id = runs["data"][0]["id"]
    run: i10.AutomationRun = i10.Automations.Runs.get(automation_id, run_id)
    print(f"Run status: {run['status']}, steps: {len(run['steps'])}")
    for run_step in run["steps"]:
        print(
            f"  Step key={run_step['key']} type={run_step['type']} status={run_step['status']}"
        )

# --- Multi-step automation: delay + wait_for_event ---
print("\n--- Create multi-step automation (delay + wait_for_event) ---")
multi: i10.Automations.CreateResponse = i10.Automations.create(
    {
        "name": "Onboarding Flow",
        "status": "disabled",
        "steps": [
            {
                "key": "trigger_1",
                "type": "trigger",
                "config": {"event_name": "user.created"},
            },
            {
                "key": "delay_1",
                "type": "delay",
                # duration is a human-readable string; "seconds" (int) is also accepted
                "config": {"duration": "30 minutes"},
            },
            {
                "key": "wait_1",
                "type": "wait_for_event",
                # timeout is a human-readable string; timeout_seconds is NOT supported
                "config": {"event_name": "user.verified", "timeout": "1 hour"},
            },
            {
                "key": "send_1",
                "type": "send_email",
                "config": {"template": {"id": tpl["id"]}},
            },
        ],
        "connections": [
            {"from": "trigger_1", "to": "delay_1"},
            {"from": "delay_1", "to": "wait_1"},
            {"from": "wait_1", "to": "send_1", "type": "event_received"},
            {"from": "wait_1", "to": "send_1", "type": "timeout"},
        ],
    }
)
multi_id = multi["id"]
print(f"Created: {multi_id}")

retrieved: i10.Automation = i10.Automations.get(multi_id)
for step in retrieved["steps"]:
    print(f"  Step key={step['key']} type={step['type']} config={step['config']}")

# --- Delete automations and template ---
print("\n--- Cleanup ---")
del1: i10.Automations.DeleteResponse = i10.Automations.remove(automation_id)
print(f"Deleted automation {del1['id']}: {del1['deleted']}")
del2: i10.Automations.DeleteResponse = i10.Automations.remove(multi_id)
print(f"Deleted automation {del2['id']}: {del2['deleted']}")
i10.Templates.remove(tpl["id"])
print(f"Deleted template {tpl['id']}")
