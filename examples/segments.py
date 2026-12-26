import os
from typing import List

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

# Create a new segment
create_params: i10.Segments.CreateParams = {
    "name": "VIP Newsletter Subscribers",
}
segment: i10.Segments.CreateSegmentResponse = i10.Segments.create(create_params)
print(f"\n✓ Created segment: {segment['id']}")
print(f"  Name: {segment['name']}")

# Get segment details
seg: i10.Segment = i10.Segments.get(segment["id"])
print(f"\n✓ Retrieved segment: {seg['name']}")
print(f"  Created at: {seg['created_at']}")

# Update the segment's name
update_params: i10.Segments.UpdateParams = {
    "name": "VIP Newsletter Subscribers (renamed)",
}
updated_segment: i10.Segments.UpdateSegmentResponse = i10.Segments.update(
    id=segment["id"], params=update_params
)
print(f"\n✓ Updated segment: {updated_segment['id']}")

# List all segments
segments: i10.Segments.ListResponse = i10.Segments.list()
print(f"\n✓ List of segments: {[s['name'] for s in segments['data']]}")
print(f"  Has more: {segments['has_more']}")

# List with pagination
if segments["data"]:
    paginated_params: i10.Segments.ListParams = {
        "limit": 5,
        "after": segments["data"][0]["id"],
    }
    paginated_segments: i10.Segments.ListResponse = i10.Segments.list(
        params=paginated_params
    )
    print(f"\n✓ Paginated results: {len(paginated_segments['data'])} segments")

# First, create a contact (using the legacy audience_id approach)
# Note: Contacts API still uses audience_id, not segment_id
contact_params: i10.Contacts.CreateParams = {
    "audience_id": segment["id"],  # Segments and audiences are now the same
    "email": "vip@example.com",
    "first_name": "VIP",
    "last_name": "User",
}
contact = i10.Contacts.create(contact_params)
print(f"\n✓ Created contact: {contact['id']}")

# Add contact to segment (using the new Contacts.segments sub-API)
add_params: i10.ContactSegments.AddParams = {
    "segment_id": segment["id"],
    "contact_id": contact["id"],
}
add_response = i10.Contacts.Segments.add(add_params)
print(f"\n✓ Added contact to segment: {add_response['id']}")

# Alternative: Add by email instead of contact_id
add_by_email_params: i10.ContactSegments.AddParams = {
    "segment_id": segment["id"],
    "email": "another-vip@example.com",
}
# add_response2 = i10.Contacts.Segments.add(add_by_email_params)
# print(f"✓ Added contact (by email) to segment: {add_response2['id']}")

# List all segments for a contact
list_params: i10.ContactSegments.ListParams = {
    "contact_id": contact["id"],
}
contact_segments = i10.Contacts.Segments.list(list_params)
print(f"\n✓ Contact is in {len(contact_segments['data'])} segment(s):")
for cs in contact_segments["data"]:
    print(f"  - {cs['name']} (ID: {cs['id']})")

# Alternative: List by email
list_by_email_params: i10.ContactSegments.ListParams = {
    "email": "vip@example.com",
}
# contact_segments2 = i10.Contacts.Segments.list(list_by_email_params)

# Remove contact from segment
remove_params: i10.ContactSegments.RemoveParams = {
    "segment_id": segment["id"],
    "contact_id": contact["id"],
}
remove_response = i10.Contacts.Segments.remove(remove_params)
print(f"\n✓ Removed contact from segment")
print(f"  Deleted: {remove_response['deleted']}")

# Clean up: Remove the contact
i10.Contacts.remove(audience_id=segment["id"], id=contact["id"])
print(f"\n✓ Deleted contact: {contact['id']}")

# Clean up: Remove the segment
rmed: i10.Segments.RemoveSegmentResponse = i10.Segments.remove(id=segment["id"])
print(f"\n✓ Deleted segment: {segment['id']}")
print(f"  Deleted: {rmed['deleted']}")
