from typing import Any, Dict

from typing_extensions import NotRequired, TypedDict


class Segment(TypedDict):
    object: NotRequired[str]
    """
    The object type, "segment".
    """
    id: str
    """
    The unique identifier of the segment.
    """
    name: str
    """
    The name of the segment.
    """
    audience_id: NotRequired[str]
    """
    The ID of the audience this segment belongs to (deprecated).
    """
    filter: NotRequired[Dict[str, Any]]
    """
    Filter conditions for the segment.
    """
    created_at: str
    """
    The date and time the segment was created.
    """
