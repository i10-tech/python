import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Create a contact property
create_params: i10.ContactProperties.CreateParams = {
    "key": "age",
    "type": "number",
    "fallback_value": 0,
}
create_response: i10.ContactProperties.CreateResponse = i10.ContactProperties.create(
    create_params
)
print(f"Created contact property: {create_response}")

# List all contact properties
list_response: i10.ContactProperties.ListResponse = i10.ContactProperties.list()
print(f"Contact properties: {list_response}")

# List with pagination
list_params: i10.ContactProperties.ListParams = {"limit": 10}
paginated_response: i10.ContactProperties.ListResponse = i10.ContactProperties.list(
    list_params
)
print(f"Limited contact properties: {paginated_response}")
print(f"Has more: {paginated_response.get('has_more', False)}")

# Get a specific contact property
property_id: str = create_response["id"]
property_details: i10.ContactProperty = i10.ContactProperties.get(property_id)
print(f"Contact property details: {property_details}")

# Update a contact property
update_params: i10.ContactProperties.UpdateParams = {
    "id": property_id,
    "fallback_value": 18,
}
update_response: i10.ContactProperties.UpdateResponse = i10.ContactProperties.update(
    update_params
)
print(f"Updated contact property: {update_response}")

# Remove a contact property
remove_response: i10.ContactProperties.RemoveResponse = i10.ContactProperties.remove(
    property_id
)
print(f"Removed contact property: {remove_response}")
