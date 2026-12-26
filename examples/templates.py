"""Example usage of the Templates API."""

import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Define template variables with explicit typing
variables: List[i10.Variable] = [
    {
        "key": "NAME",
        "type": "string",
        "fallback_value": "user",
    },
    {
        "key": "AGE",
        "type": "number",
        "fallback_value": 25,
    },
]

# Create a new template with variables
create_params: i10.Templates.CreateParams = {
    "name": "welcome-email",
    "html": "<strong>Hey, {{{NAME}}}, you are {{{AGE}}} years old.</strong>",
    "variables": variables,
}

template: i10.Templates.CreateResponse = i10.Templates.create(create_params)
print(f"Created template: {template['id']}")

# Publish the template to make it available for use
published: i10.Templates.PublishResponse = i10.Templates.publish(template["id"])
print(f"Published template: {published['id']}")

# Duplicate a template
duplicated: i10.Templates.DuplicateResponse = i10.Templates.duplicate(template["id"])
print(f"Duplicated template: {duplicated['id']}")

# Get a template by ID
retrieved_template: i10.Template = i10.Templates.get(template["id"])
print(f"Retrieved template: {retrieved_template['name']}")
print(f"Has unpublished versions: {retrieved_template['has_unpublished_versions']}")

# Update a template (update just the name, keep HTML/variables the same)
update_params: i10.Templates.UpdateParams = {
    "id": template["id"],
    "name": "updated-welcome-email",
}
updated: i10.Templates.UpdateResponse = i10.Templates.update(update_params)
print(f"Updated template: {updated['id']}")

# List all templates with pagination
list_params: i10.Templates.ListParams = {
    "limit": 10,
}
templates: i10.Templates.ListResponse = i10.Templates.list(list_params)
print(f"Total templates: {len(templates['data'])}")
for t in templates["data"]:
    print(f"  - {t['name']} ({t['id']})")

# Delete templates (cleanup)
removed: i10.Templates.RemoveResponse = i10.Templates.remove(template["id"])
print(f"Deleted template: {removed['id']}, deleted={removed['deleted']}")

removed_dup: i10.Templates.RemoveResponse = i10.Templates.remove(duplicated["id"])
print(
    f"Deleted duplicated template: {removed_dup['id']}, deleted={removed_dup['deleted']}"
)
