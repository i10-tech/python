import base64
from typing import Any, Dict, List, Mapping


def with_encoded_attachments(email: Mapping[str, Any]) -> Dict[str, Any]:
    """The email with the bytes of its files written as base64, as the API takes them."""
    params = dict(email)
    if params.get("attachments"):
        params["attachments"] = [_encoded(file) for file in params["attachments"]]
    return params


def with_encoded_batch(emails: List[Any]) -> List[Dict[str, Any]]:
    return [with_encoded_attachments(email) for email in emails]


def _encoded(attachment: Mapping[str, Any]) -> Mapping[str, Any]:
    content = attachment.get("content")
    if not isinstance(content, (list, bytes, bytearray)):
        return attachment
    return {**attachment, "content": base64.b64encode(bytes(content)).decode("ascii")}
