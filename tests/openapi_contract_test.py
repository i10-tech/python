import asyncio
import os
import re
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import (Any, Callable, Dict, List, Mapping, Optional, Set, Tuple,
                    Union)
from urllib.parse import parse_qs, urlsplit

import pytest
import yaml

import i10
from i10.http_client import HTTPClient
from i10.http_client_async import AsyncHTTPClient

# Sample path parameter tokens used by probes, mapped back to OpenAPI placeholders.
_ID_SEGMENTS: Dict[str, str] = {
    "em_1": "{email_id}",
    "att_1": "{attachment_id}",
    "dom_1": "{domain_id}",
    "key_1": "{api_key_id}",
    "grant_1": "{oauth_grant_id}",
    "tpl_1": "{id}",
    "ct_1": "{id}",
    "imp_1": "{id}",
    "ctseg_1": "{contact_id}",
    "seg_1": "{segment_id}",
    "bc_1": "{id}",
    "wh_1": "{webhook_id}",
    "ev_1": "{event_id}",
    "segid_1": "{id}",
    "top_1": "{id}",
    "prop_1": "{id}",
    "log_1": "{log_id}",
    "auto_1": "{automation_id}",
    "run_1": "{run_id}",
    "evid_1": "{identifier}",
    "sup_1": "{suppression}",
    "inb_1": "{inbox_id}",
    "lbl_1": "{label_id}",
    "thr_1": "{thread_id}",
    "drf_1": "{draft_id}",
    "sec_1": "{security_check_id}",
}

# Upstream SDK UpdateParams dicts that keep their path identifier key in the
# serialized PATCH payload (matches upstream SDK behavior).
_UPSTREAM_PATH_ID_IN_BODY: Dict[str, Set[str]] = {
    "PATCH /emails/{email_id}": {"id"},
    "PATCH /domains/{domain_id}": {"id"},
    "PATCH /contacts/{id}": {"id"},
    "POST /contacts/{contact_id}/segments/{segment_id}": {"contact_id", "segment_id"},
    "PATCH /broadcasts/{id}": {"broadcast_id"},
    "POST /broadcasts/{id}/send": {"broadcast_id"},
    "PATCH /webhooks/{webhook_id}": {"webhook_id"},
}

# Endpoints supported by i10 beyond the base OpenAPI spec (all 150 are now in the spec).
_EXTRA_I10_OPERATIONS: Set[str] = set()


@dataclass(frozen=True)
class CapturedRequest:
    method: str
    path: str
    query_keys: frozenset[str]
    body_keys: frozenset[str]


class _RecorderSyncClient(HTTPClient):
    def __init__(self) -> None:
        self.last: Optional[CapturedRequest] = None

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[Any, Any], List[Any]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.last = _capture(method, url, json, files, data)
        return (
            b'{"id": "ok", "object": "ok", "data": [], "has_more": false}',
            200,
            {"content-type": "application/json"},
        )


class _RecorderAsyncClient(AsyncHTTPClient):
    def __init__(self) -> None:
        self.last: Optional[CapturedRequest] = None

    async def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[Any, Any], List[Any]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.last = _capture(method, url, json, files, data)
        return (
            b'{"id": "ok", "object": "ok", "data": [], "has_more": false}',
            200,
            {"content-type": "application/json"},
        )


def _capture(
    method: str,
    url: str,
    json_body: Optional[Union[Dict[Any, Any], List[Any]]],
    files: Optional[Dict[str, Any]],
    data: Optional[Dict[str, str]],
) -> CapturedRequest:
    parsed = urlsplit(url)
    query_keys = frozenset(parse_qs(parsed.query, keep_blank_values=True).keys())
    body_keys: Set[str] = set()
    if isinstance(json_body, dict):
        body_keys.update(json_body.keys())
    elif isinstance(json_body, list):
        for item in json_body:
            if isinstance(item, dict):
                body_keys.update(item.keys())
    if files:
        body_keys.update(files.keys())
    if data:
        body_keys.update(data.keys())
    return CapturedRequest(
        method=method.upper(),
        path=parsed.path,
        query_keys=query_keys,
        body_keys=frozenset(body_keys),
    )


def _normalize_path(path: str) -> str:
    parts = path.split("/")
    return "/".join(_ID_SEGMENTS.get(part, part) for part in parts)


@dataclass(frozen=True)
class OperationProbe:
    spec_op: str
    expected_method: str
    expected_path: str
    sync_call: Callable[[], Any]
    async_call: Callable[[], Any]
    expected_body_keys: frozenset[str] = frozenset()
    expected_query_keys: frozenset[str] = frozenset()
    deprecated_alias: bool = False


def _build_probes() -> List[OperationProbe]:
    """Every one of the 150 API operations (146 OpenAPI + 4 security checks)."""
    return [
        # Emails (14)
        OperationProbe(
            "POST /emails",
            "POST",
            "/emails",
            lambda: i10.Emails.send(
                {
                    "from": "a@example.com",
                    "to": ["b@example.com"],
                    "subject": "Hi",
                    "html": "<p>Hi</p>",
                }
            ),
            lambda: i10.Emails.send_async(
                {
                    "from": "a@example.com",
                    "to": ["b@example.com"],
                    "subject": "Hi",
                    "html": "<p>Hi</p>",
                }
            ),
            expected_body_keys=frozenset({"from", "to", "subject", "html"}),
        ),
        OperationProbe(
            "GET /emails",
            "GET",
            "/emails",
            lambda: i10.Emails.list({"limit": 10}),
            lambda: i10.Emails.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /emails/{email_id}",
            "GET",
            "/emails/{email_id}",
            lambda: i10.Emails.get("em_1"),
            lambda: i10.Emails.get_async("em_1"),
        ),
        OperationProbe(
            "PATCH /emails/{email_id}",
            "PATCH",
            "/emails/{email_id}",
            lambda: i10.Emails.update(
                {"id": "em_1", "scheduled_at": "2027-01-01T00:00:00Z"}
            ),
            lambda: i10.Emails.update_async(
                {"id": "em_1", "scheduled_at": "2027-01-01T00:00:00Z"}
            ),
            expected_body_keys=frozenset({"id", "scheduled_at"}),
        ),
        OperationProbe(
            "POST /emails/{email_id}/cancel",
            "POST",
            "/emails/{email_id}/cancel",
            lambda: i10.Emails.cancel("em_1"),
            lambda: i10.Emails.cancel_async("em_1"),
        ),
        OperationProbe(
            "POST /emails/{email_id}/share",
            "POST",
            "/emails/{email_id}/share",
            lambda: i10.Emails.share("em_1", {"expires_in": "1d"}),
            lambda: i10.Emails.share_async("em_1", {"expires_in": "1d"}),
            expected_body_keys=frozenset({"expires_in"}),
        ),
        OperationProbe(
            "POST /emails/batch",
            "POST",
            "/emails/batch",
            lambda: i10.Batch.send(
                [
                    {
                        "from": "a@example.com",
                        "to": ["b@example.com"],
                        "subject": "Hi",
                        "html": "<p>Hi</p>",
                    }
                ]
            ),
            lambda: i10.Batch.send_async(
                [
                    {
                        "from": "a@example.com",
                        "to": ["b@example.com"],
                        "subject": "Hi",
                        "html": "<p>Hi</p>",
                    }
                ]
            ),
            expected_body_keys=frozenset({"from", "to", "subject", "html"}),
        ),
        OperationProbe(
            "GET /emails/{email_id}/attachments",
            "GET",
            "/emails/{email_id}/attachments",
            lambda: i10.Emails.Attachments.list("em_1", {"limit": 5}),
            lambda: i10.Emails.Attachments.list_async("em_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /emails/{email_id}/attachments/{attachment_id}",
            "GET",
            "/emails/{email_id}/attachments/{attachment_id}",
            lambda: i10.Emails.Attachments.get("em_1", "att_1"),
            lambda: i10.Emails.Attachments.get_async("em_1", "att_1"),
        ),
        OperationProbe(
            "GET /emails/receiving",
            "GET",
            "/emails/receiving",
            lambda: i10.Emails.Receiving.list({"limit": 10}),
            lambda: i10.Emails.Receiving.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /emails/receiving/{email_id}",
            "GET",
            "/emails/receiving/{email_id}",
            lambda: i10.Emails.Receiving.get("em_1", {"html_format": "cid"}),
            lambda: i10.Emails.Receiving.get_async("em_1", {"html_format": "cid"}),
            expected_query_keys=frozenset({"html_format"}),
        ),
        OperationProbe(
            "GET /emails/receiving/{email_id}/attachments",
            "GET",
            "/emails/receiving/{email_id}/attachments",
            lambda: i10.Emails.Receiving.Attachments.list("em_1", {"limit": 5}),
            lambda: i10.Emails.Receiving.Attachments.list_async("em_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /emails/receiving/{email_id}/attachments/{attachment_id}",
            "GET",
            "/emails/receiving/{email_id}/attachments/{attachment_id}",
            lambda: i10.Emails.Receiving.Attachments.get("em_1", "att_1"),
            lambda: i10.Emails.Receiving.Attachments.get_async("em_1", "att_1"),
        ),
        OperationProbe(
            "GET /emails/metrics",
            "GET",
            "/emails/metrics",
            lambda: i10.Emails.metrics({"granularity": "daily"}),
            lambda: i10.Emails.metrics_async({"granularity": "daily"}),
            expected_query_keys=frozenset({"granularity"}),
        ),
        # Domains (11)
        OperationProbe(
            "POST /domains",
            "POST",
            "/domains",
            lambda: i10.Domains.create({"name": "example.com"}),
            lambda: i10.Domains.create_async({"name": "example.com"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "GET /domains",
            "GET",
            "/domains",
            lambda: i10.Domains.list({"limit": 10}),
            lambda: i10.Domains.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /domains/{domain_id}",
            "GET",
            "/domains/{domain_id}",
            lambda: i10.Domains.get("dom_1"),
            lambda: i10.Domains.get_async("dom_1"),
        ),
        OperationProbe(
            "PATCH /domains/{domain_id}",
            "PATCH",
            "/domains/{domain_id}",
            lambda: i10.Domains.update({"id": "dom_1", "open_tracking": True}),
            lambda: i10.Domains.update_async({"id": "dom_1", "open_tracking": True}),
            expected_body_keys=frozenset({"id", "open_tracking"}),
        ),
        OperationProbe(
            "DELETE /domains/{domain_id}",
            "DELETE",
            "/domains/{domain_id}",
            lambda: i10.Domains.remove("dom_1"),
            lambda: i10.Domains.remove_async("dom_1"),
        ),
        OperationProbe(
            "POST /domains/{domain_id}/verify",
            "POST",
            "/domains/{domain_id}/verify",
            lambda: i10.Domains.verify("dom_1", {"scope": ["forge"]}),
            lambda: i10.Domains.verify_async("dom_1", {"scope": ["forge"]}),
            expected_body_keys=frozenset({"scope"}),
        ),
        OperationProbe(
            "POST /domains/{domain_id}/forge",
            "POST",
            "/domains/{domain_id}/forge",
            lambda: i10.DomainForge.enable(
                {"id": "dom_1", "custom_return_path": "send"}
            ),
            lambda: i10.DomainForge.enable_async(
                {"id": "dom_1", "custom_return_path": "send"}
            ),
            expected_body_keys=frozenset({"custom_return_path"}),
        ),
        OperationProbe(
            "GET /domains/{domain_id}/connect-link",
            "GET",
            "/domains/{domain_id}/connect-link",
            lambda: i10.Domains.get_connect_link("dom_1"),
            lambda: i10.Domains.get_connect_link_async("dom_1"),
        ),
        OperationProbe(
            "POST /domains/claim",
            "POST",
            "/domains/claim",
            lambda: i10.DomainClaims.create({"name": "example.com"}),
            lambda: i10.DomainClaims.create_async({"name": "example.com"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "GET /domains/{domain_id}/claim",
            "GET",
            "/domains/{domain_id}/claim",
            lambda: i10.DomainClaims.get("dom_1"),
            lambda: i10.DomainClaims.get_async("dom_1"),
        ),
        OperationProbe(
            "POST /domains/{domain_id}/claim/verify",
            "POST",
            "/domains/{domain_id}/claim/verify",
            lambda: i10.DomainClaims.verify("dom_1"),
            lambda: i10.DomainClaims.verify_async("dom_1"),
        ),
        # API Keys (4)
        OperationProbe(
            "POST /api-keys",
            "POST",
            "/api-keys",
            lambda: i10.ApiKeys.create({"name": "prod"}),
            lambda: i10.ApiKeys.create_async({"name": "prod"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "GET /api-keys",
            "GET",
            "/api-keys",
            lambda: i10.ApiKeys.list({"limit": 10}),
            lambda: i10.ApiKeys.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "PATCH /api-keys/{api_key_id}",
            "PATCH",
            "/api-keys/{api_key_id}",
            lambda: i10.ApiKeys.update({"id": "key_1", "name": "renamed"}),
            lambda: i10.ApiKeys.update_async({"id": "key_1", "name": "renamed"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /api-keys/{api_key_id}",
            "DELETE",
            "/api-keys/{api_key_id}",
            lambda: i10.ApiKeys.remove("key_1"),
            lambda: i10.ApiKeys.remove_async("key_1"),
        ),
        # OAuth Grants (2)
        OperationProbe(
            "GET /oauth/grants",
            "GET",
            "/oauth/grants",
            lambda: i10.OAuthGrants.list({"limit": 10}),
            lambda: i10.OAuthGrants.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "DELETE /oauth/grants/{oauth_grant_id}",
            "DELETE",
            "/oauth/grants/{oauth_grant_id}",
            lambda: i10.OAuthGrants.revoke("grant_1"),
            lambda: i10.OAuthGrants.revoke_async("grant_1"),
        ),
        # Security Checks (4)
        OperationProbe(
            "GET /security-checks",
            "GET",
            "/security-checks",
            lambda: i10.SecurityChecks.list(),
            lambda: i10.SecurityChecks.list_async(),
        ),
        OperationProbe(
            "POST /security-checks/recheck",
            "POST",
            "/security-checks/recheck",
            lambda: i10.SecurityChecks.recheck(),
            lambda: i10.SecurityChecks.recheck_async(),
        ),
        OperationProbe(
            "GET /security-checks/{security_check_id}",
            "GET",
            "/security-checks/{security_check_id}",
            lambda: i10.SecurityChecks.get("sec_1"),
            lambda: i10.SecurityChecks.get_async("sec_1"),
        ),
        OperationProbe(
            "GET /security-checks/{security_check_id}/findings",
            "GET",
            "/security-checks/{security_check_id}/findings",
            lambda: i10.SecurityChecks.list_findings("sec_1"),
            lambda: i10.SecurityChecks.list_findings_async("sec_1"),
        ),
        # Templates (7)
        OperationProbe(
            "POST /templates",
            "POST",
            "/templates",
            lambda: i10.Templates.create({"name": "welcome", "html": "<p>Hi</p>"}),
            lambda: i10.Templates.create_async(
                {"name": "welcome", "html": "<p>Hi</p>"}
            ),
            expected_body_keys=frozenset({"name", "html"}),
        ),
        OperationProbe(
            "GET /templates",
            "GET",
            "/templates",
            lambda: i10.Templates.list({"limit": 10}),
            lambda: i10.Templates.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /templates/{id}",
            "GET",
            "/templates/{id}",
            lambda: i10.Templates.get("tpl_1"),
            lambda: i10.Templates.get_async("tpl_1"),
        ),
        OperationProbe(
            "PATCH /templates/{id}",
            "PATCH",
            "/templates/{id}",
            lambda: i10.Templates.update({"id": "tpl_1", "name": "welcome-v2"}),
            lambda: i10.Templates.update_async({"id": "tpl_1", "name": "welcome-v2"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /templates/{id}",
            "DELETE",
            "/templates/{id}",
            lambda: i10.Templates.remove("tpl_1"),
            lambda: i10.Templates.remove_async("tpl_1"),
        ),
        OperationProbe(
            "POST /templates/{id}/publish",
            "POST",
            "/templates/{id}/publish",
            lambda: i10.Templates.publish("tpl_1"),
            lambda: i10.Templates.publish_async("tpl_1"),
        ),
        OperationProbe(
            "POST /templates/{id}/duplicate",
            "POST",
            "/templates/{id}/duplicate",
            lambda: i10.Templates.duplicate("tpl_1"),
            lambda: i10.Templates.duplicate_async("tpl_1"),
        ),
        # Contacts & Contact Imports/Segments/Topics (13)
        OperationProbe(
            "POST /contacts",
            "POST",
            "/contacts",
            lambda: i10.Contacts.create({"email": "ada@example.com"}),
            lambda: i10.Contacts.create_async({"email": "ada@example.com"}),
            expected_body_keys=frozenset({"email"}),
        ),
        OperationProbe(
            "GET /contacts",
            "GET",
            "/contacts",
            lambda: i10.Contacts.list(params={"limit": 10}),
            lambda: i10.Contacts.list_async(params={"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /contacts/{id}",
            "GET",
            "/contacts/{id}",
            lambda: i10.Contacts.get(id="ct_1"),
            lambda: i10.Contacts.get_async(id="ct_1"),
        ),
        OperationProbe(
            "PATCH /contacts/{id}",
            "PATCH",
            "/contacts/{id}",
            lambda: i10.Contacts.update({"id": "ct_1", "first_name": "Ada"}),
            lambda: i10.Contacts.update_async({"id": "ct_1", "first_name": "Ada"}),
            expected_body_keys=frozenset({"id", "first_name"}),
        ),
        OperationProbe(
            "DELETE /contacts/{id}",
            "DELETE",
            "/contacts/{id}",
            lambda: i10.Contacts.remove(id="ct_1"),
            lambda: i10.Contacts.remove_async(id="ct_1"),
        ),
        OperationProbe(
            "POST /contacts/imports",
            "POST",
            "/contacts/imports",
            lambda: i10.ContactImports.create(
                {"file": b"email\nada@example.com\n", "on_conflict": "upsert"}
            ),
            lambda: i10.ContactImports.create_async(
                {"file": b"email\nada@example.com\n", "on_conflict": "upsert"}
            ),
            expected_body_keys=frozenset({"file", "on_conflict"}),
        ),
        OperationProbe(
            "GET /contacts/imports",
            "GET",
            "/contacts/imports",
            lambda: i10.ContactImports.list({"limit": 10}),
            lambda: i10.ContactImports.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /contacts/imports/{id}",
            "GET",
            "/contacts/imports/{id}",
            lambda: i10.ContactImports.get("imp_1"),
            lambda: i10.ContactImports.get_async("imp_1"),
        ),
        OperationProbe(
            "GET /contacts/{contact_id}/segments",
            "GET",
            "/contacts/{contact_id}/segments",
            lambda: i10.ContactSegments.list({"contact_id": "ctseg_1"}, {"limit": 5}),
            lambda: i10.ContactSegments.list_async(
                {"contact_id": "ctseg_1"}, {"limit": 5}
            ),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "POST /contacts/{contact_id}/segments/{segment_id}",
            "POST",
            "/contacts/{contact_id}/segments/{segment_id}",
            lambda: i10.ContactSegments.add(
                {"contact_id": "ctseg_1", "segment_id": "seg_1"}
            ),
            lambda: i10.ContactSegments.add_async(
                {"contact_id": "ctseg_1", "segment_id": "seg_1"}
            ),
            expected_body_keys=frozenset({"contact_id", "segment_id"}),
        ),
        OperationProbe(
            "DELETE /contacts/{contact_id}/segments/{segment_id}",
            "DELETE",
            "/contacts/{contact_id}/segments/{segment_id}",
            lambda: i10.ContactSegments.remove(
                {"contact_id": "ctseg_1", "segment_id": "seg_1"}
            ),
            lambda: i10.ContactSegments.remove_async(
                {"contact_id": "ctseg_1", "segment_id": "seg_1"}
            ),
        ),
        OperationProbe(
            "GET /contacts/{contact_id}/topics",
            "GET",
            "/contacts/{contact_id}/topics",
            lambda: i10.ContactsTopics.list(contact_id="ctseg_1", params={"limit": 5}),
            lambda: i10.ContactsTopics.list_async(
                contact_id="ctseg_1", params={"limit": 5}
            ),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "PATCH /contacts/{contact_id}/topics",
            "PATCH",
            "/contacts/{contact_id}/topics",
            lambda: i10.ContactsTopics.update(
                {
                    "id": "ctseg_1",
                    "topics": [{"id": "top_1", "subscription": "opt_in"}],
                }
            ),
            lambda: i10.ContactsTopics.update_async(
                {
                    "id": "ctseg_1",
                    "topics": [{"id": "top_1", "subscription": "opt_in"}],
                }
            ),
            expected_body_keys=frozenset({"id", "subscription"}),
        ),
        # Broadcasts (10)
        OperationProbe(
            "POST /broadcasts",
            "POST",
            "/broadcasts",
            lambda: i10.Broadcasts.create(
                {
                    "segment_id": "seg_1",
                    "from": "a@example.com",
                    "subject": "News",
                    "html": "<p>Hi</p>",
                }
            ),
            lambda: i10.Broadcasts.create_async(
                {
                    "segment_id": "seg_1",
                    "from": "a@example.com",
                    "subject": "News",
                    "html": "<p>Hi</p>",
                }
            ),
            expected_body_keys=frozenset({"segment_id", "from", "subject", "html"}),
        ),
        OperationProbe(
            "GET /broadcasts",
            "GET",
            "/broadcasts",
            lambda: i10.Broadcasts.list({"limit": 10}),
            lambda: i10.Broadcasts.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /broadcasts/{id}",
            "GET",
            "/broadcasts/{id}",
            lambda: i10.Broadcasts.get("bc_1"),
            lambda: i10.Broadcasts.get_async("bc_1"),
        ),
        OperationProbe(
            "PATCH /broadcasts/{id}",
            "PATCH",
            "/broadcasts/{id}",
            lambda: i10.Broadcasts.update({"broadcast_id": "bc_1", "subject": "New"}),
            lambda: i10.Broadcasts.update_async(
                {"broadcast_id": "bc_1", "subject": "New"}
            ),
            expected_body_keys=frozenset({"broadcast_id", "subject"}),
        ),
        OperationProbe(
            "DELETE /broadcasts/{id}",
            "DELETE",
            "/broadcasts/{id}",
            lambda: i10.Broadcasts.remove("bc_1"),
            lambda: i10.Broadcasts.remove_async("bc_1"),
        ),
        OperationProbe(
            "POST /broadcasts/{id}/send",
            "POST",
            "/broadcasts/{id}/send",
            lambda: i10.Broadcasts.send(
                {"broadcast_id": "bc_1", "scheduled_at": "in 1 min"}
            ),
            lambda: i10.Broadcasts.send_async(
                {"broadcast_id": "bc_1", "scheduled_at": "in 1 min"}
            ),
            expected_body_keys=frozenset({"broadcast_id", "scheduled_at"}),
        ),
        OperationProbe(
            "POST /broadcasts/{id}/cancel",
            "POST",
            "/broadcasts/{id}/cancel",
            lambda: i10.Broadcasts.cancel("bc_1"),
            lambda: i10.Broadcasts.cancel_async("bc_1"),
        ),
        OperationProbe(
            "POST /broadcasts/{id}/duplicate",
            "POST",
            "/broadcasts/{id}/duplicate",
            lambda: i10.Broadcasts.duplicate("bc_1"),
            lambda: i10.Broadcasts.duplicate_async("bc_1"),
        ),
        OperationProbe(
            "GET /broadcasts/{id}/recipients",
            "GET",
            "/broadcasts/{id}/recipients",
            lambda: i10.Broadcasts.recipients("bc_1", {"type": "delivered"}),
            lambda: i10.Broadcasts.recipients_async("bc_1", {"type": "delivered"}),
            expected_query_keys=frozenset({"type"}),
        ),
        OperationProbe(
            "GET /broadcasts/{id}/clicked-links",
            "GET",
            "/broadcasts/{id}/clicked-links",
            lambda: i10.Broadcasts.clicked_links("bc_1", {"limit": 5}),
            lambda: i10.Broadcasts.clicked_links_async("bc_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        # Webhooks (10)
        OperationProbe(
            "POST /webhooks",
            "POST",
            "/webhooks",
            lambda: i10.Webhooks.create(
                {"endpoint": "https://example.com/wh", "events": ["email.sent"]}
            ),
            lambda: i10.Webhooks.create_async(
                {"endpoint": "https://example.com/wh", "events": ["email.sent"]}
            ),
            expected_body_keys=frozenset({"endpoint", "events"}),
        ),
        OperationProbe(
            "GET /webhooks",
            "GET",
            "/webhooks",
            lambda: i10.Webhooks.list({"limit": 10}),
            lambda: i10.Webhooks.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /webhooks/{webhook_id}",
            "GET",
            "/webhooks/{webhook_id}",
            lambda: i10.Webhooks.get("wh_1"),
            lambda: i10.Webhooks.get_async("wh_1"),
        ),
        OperationProbe(
            "PATCH /webhooks/{webhook_id}",
            "PATCH",
            "/webhooks/{webhook_id}",
            lambda: i10.Webhooks.update({"webhook_id": "wh_1", "status": "disabled"}),
            lambda: i10.Webhooks.update_async(
                {"webhook_id": "wh_1", "status": "disabled"}
            ),
            expected_body_keys=frozenset({"webhook_id", "status"}),
        ),
        OperationProbe(
            "DELETE /webhooks/{webhook_id}",
            "DELETE",
            "/webhooks/{webhook_id}",
            lambda: i10.Webhooks.remove("wh_1"),
            lambda: i10.Webhooks.remove_async("wh_1"),
        ),
        OperationProbe(
            "POST /webhooks/{webhook_id}/signing-secret/rotate",
            "POST",
            "/webhooks/{webhook_id}/signing-secret/rotate",
            lambda: i10.Webhooks.rotate_signing_secret("wh_1"),
            lambda: i10.Webhooks.rotate_signing_secret_async("wh_1"),
        ),
        OperationProbe(
            "GET /webhooks/{webhook_id}/events",
            "GET",
            "/webhooks/{webhook_id}/events",
            lambda: i10.Webhooks.list_events("wh_1", {"limit": 5}),
            lambda: i10.Webhooks.list_events_async("wh_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /webhooks/{webhook_id}/events/{event_id}",
            "GET",
            "/webhooks/{webhook_id}/events/{event_id}",
            lambda: i10.Webhooks.get_event("wh_1", "ev_1"),
            lambda: i10.Webhooks.get_event_async("wh_1", "ev_1"),
        ),
        OperationProbe(
            "POST /webhooks/{webhook_id}/events/{event_id}/replay",
            "POST",
            "/webhooks/{webhook_id}/events/{event_id}/replay",
            lambda: i10.Webhooks.replay_event("wh_1", "ev_1"),
            lambda: i10.Webhooks.replay_event_async("wh_1", "ev_1"),
        ),
        OperationProbe(
            "GET /webhooks/{webhook_id}/events/{event_id}/attempts",
            "GET",
            "/webhooks/{webhook_id}/events/{event_id}/attempts",
            lambda: i10.Webhooks.list_event_attempts("wh_1", "ev_1", {"limit": 5}),
            lambda: i10.Webhooks.list_event_attempts_async(
                "wh_1", "ev_1", {"limit": 5}
            ),
            expected_query_keys=frozenset({"limit"}),
        ),
        # Segments (6) + deprecated Audiences aliases (4)
        OperationProbe(
            "POST /segments",
            "POST",
            "/segments",
            lambda: i10.Segments.create({"name": "VIP"}),
            lambda: i10.Segments.create_async({"name": "VIP"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "GET /segments",
            "GET",
            "/segments",
            lambda: i10.Segments.list({"limit": 10}),
            lambda: i10.Segments.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /segments/{id}",
            "GET",
            "/segments/{id}",
            lambda: i10.Segments.get("segid_1"),
            lambda: i10.Segments.get_async("segid_1"),
        ),
        OperationProbe(
            "PATCH /segments/{id}",
            "PATCH",
            "/segments/{id}",
            lambda: i10.Segments.update("segid_1", {"name": "VIP2"}),
            lambda: i10.Segments.update_async("segid_1", {"name": "VIP2"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /segments/{id}",
            "DELETE",
            "/segments/{id}",
            lambda: i10.Segments.remove("segid_1"),
            lambda: i10.Segments.remove_async("segid_1"),
        ),
        OperationProbe(
            "GET /segments/{id}/contacts",
            "GET",
            "/segments/{id}/contacts",
            lambda: i10.Contacts.list(segment_id="segid_1", params={"limit": 5}),
            lambda: i10.Contacts.list_async(segment_id="segid_1", params={"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "POST /audiences",
            "POST",
            "/segments",
            lambda: i10.Audiences.create({"name": "All"}),
            lambda: i10.Audiences.create_async({"name": "All"}),
            expected_body_keys=frozenset({"name"}),
            deprecated_alias=True,
        ),
        OperationProbe(
            "GET /audiences",
            "GET",
            "/segments",
            lambda: i10.Audiences.list(),
            lambda: i10.Audiences.list_async(),
            deprecated_alias=True,
        ),
        OperationProbe(
            "GET /audiences/{id}",
            "GET",
            "/segments/{id}",
            lambda: i10.Audiences.get("segid_1"),
            lambda: i10.Audiences.get_async("segid_1"),
            deprecated_alias=True,
        ),
        OperationProbe(
            "DELETE /audiences/{id}",
            "DELETE",
            "/segments/{id}",
            lambda: i10.Audiences.remove("segid_1"),
            lambda: i10.Audiences.remove_async("segid_1"),
            deprecated_alias=True,
        ),
        # Topics (5)
        OperationProbe(
            "POST /topics",
            "POST",
            "/topics",
            lambda: i10.Topics.create(
                {"name": "Product", "default_subscription": "opt_in"}
            ),
            lambda: i10.Topics.create_async(
                {"name": "Product", "default_subscription": "opt_in"}
            ),
            expected_body_keys=frozenset({"name", "default_subscription"}),
        ),
        OperationProbe(
            "GET /topics",
            "GET",
            "/topics",
            lambda: i10.Topics.list({"limit": 10}),
            lambda: i10.Topics.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /topics/{id}",
            "GET",
            "/topics/{id}",
            lambda: i10.Topics.get("top_1"),
            lambda: i10.Topics.get_async("top_1"),
        ),
        OperationProbe(
            "PATCH /topics/{id}",
            "PATCH",
            "/topics/{id}",
            lambda: i10.Topics.update("top_1", {"name": "Updates"}),
            lambda: i10.Topics.update_async("top_1", {"name": "Updates"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /topics/{id}",
            "DELETE",
            "/topics/{id}",
            lambda: i10.Topics.remove("top_1"),
            lambda: i10.Topics.remove_async("top_1"),
        ),
        # Contact Properties (5)
        OperationProbe(
            "POST /contact-properties",
            "POST",
            "/contact-properties",
            lambda: i10.ContactProperties.create({"key": "plan", "type": "string"}),
            lambda: i10.ContactProperties.create_async(
                {"key": "plan", "type": "string"}
            ),
            expected_body_keys=frozenset({"key", "type"}),
        ),
        OperationProbe(
            "GET /contact-properties",
            "GET",
            "/contact-properties",
            lambda: i10.ContactProperties.list({"limit": 10}),
            lambda: i10.ContactProperties.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /contact-properties/{id}",
            "GET",
            "/contact-properties/{id}",
            lambda: i10.ContactProperties.get("prop_1"),
            lambda: i10.ContactProperties.get_async("prop_1"),
        ),
        OperationProbe(
            "PATCH /contact-properties/{id}",
            "PATCH",
            "/contact-properties/{id}",
            lambda: i10.ContactProperties.update(
                {"id": "prop_1", "fallback_value": "free"}
            ),
            lambda: i10.ContactProperties.update_async(
                {"id": "prop_1", "fallback_value": "free"}
            ),
            expected_body_keys=frozenset({"fallback_value"}),
        ),
        OperationProbe(
            "DELETE /contact-properties/{id}",
            "DELETE",
            "/contact-properties/{id}",
            lambda: i10.ContactProperties.remove("prop_1"),
            lambda: i10.ContactProperties.remove_async("prop_1"),
        ),
        # Logs (2)
        OperationProbe(
            "GET /logs",
            "GET",
            "/logs",
            lambda: i10.Logs.list({"limit": 10}),
            lambda: i10.Logs.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /logs/{log_id}",
            "GET",
            "/logs/{log_id}",
            lambda: i10.Logs.get("log_1"),
            lambda: i10.Logs.get_async("log_1"),
        ),
        # Automations & Runs (11)
        OperationProbe(
            "POST /automations",
            "POST",
            "/automations",
            lambda: i10.Automations.create(
                {
                    "name": "Welcome",
                    "steps": [
                        {
                            "key": "t",
                            "type": "trigger",
                            "config": {"event_name": "signup"},
                        }
                    ],
                    "connections": [],
                }
            ),
            lambda: i10.Automations.create_async(
                {
                    "name": "Welcome",
                    "steps": [
                        {
                            "key": "t",
                            "type": "trigger",
                            "config": {"event_name": "signup"},
                        }
                    ],
                    "connections": [],
                }
            ),
            expected_body_keys=frozenset({"name", "steps", "connections"}),
        ),
        OperationProbe(
            "GET /automations",
            "GET",
            "/automations",
            lambda: i10.Automations.list({"status": "draining", "limit": 10}),
            lambda: i10.Automations.list_async({"status": "draining", "limit": 10}),
            expected_query_keys=frozenset({"status", "limit"}),
        ),
        OperationProbe(
            "GET /automations/{automation_id}",
            "GET",
            "/automations/{automation_id}",
            lambda: i10.Automations.get("auto_1"),
            lambda: i10.Automations.get_async("auto_1"),
        ),
        OperationProbe(
            "PATCH /automations/{automation_id}",
            "PATCH",
            "/automations/{automation_id}",
            lambda: i10.Automations.update(
                {"automation_id": "auto_1", "name": "Renamed"}
            ),
            lambda: i10.Automations.update_async(
                {"automation_id": "auto_1", "name": "Renamed"}
            ),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /automations/{automation_id}",
            "DELETE",
            "/automations/{automation_id}",
            lambda: i10.Automations.remove("auto_1"),
            lambda: i10.Automations.remove_async("auto_1"),
        ),
        OperationProbe(
            "POST /automations/{automation_id}/duplicate",
            "POST",
            "/automations/{automation_id}/duplicate",
            lambda: i10.Automations.duplicate("auto_1"),
            lambda: i10.Automations.duplicate_async("auto_1"),
        ),
        OperationProbe(
            "POST /automations/{automation_id}/stop",
            "POST",
            "/automations/{automation_id}/stop",
            lambda: i10.Automations.stop("auto_1", {"drain": True}),
            lambda: i10.Automations.stop_async("auto_1", {"drain": True}),
            expected_body_keys=frozenset({"drain"}),
        ),
        OperationProbe(
            "GET /automations/{automation_id}/runs",
            "GET",
            "/automations/{automation_id}/runs",
            lambda: i10.Automations.Runs.list("auto_1", {"status": "running"}),
            lambda: i10.Automations.Runs.list_async("auto_1", {"status": "running"}),
            expected_query_keys=frozenset({"status"}),
        ),
        OperationProbe(
            "GET /automations/{automation_id}/runs/{run_id}",
            "GET",
            "/automations/{automation_id}/runs/{run_id}",
            lambda: i10.Automations.Runs.get("auto_1", "run_1"),
            lambda: i10.Automations.Runs.get_async("auto_1", "run_1"),
        ),
        OperationProbe(
            "POST /automations/{automation_id}/runs/{run_id}/cancel",
            "POST",
            "/automations/{automation_id}/runs/{run_id}/cancel",
            lambda: i10.Automations.Runs.cancel("auto_1", "run_1"),
            lambda: i10.Automations.Runs.cancel_async("auto_1", "run_1"),
        ),
        OperationProbe(
            "POST /automations/{automation_id}/runs/{run_id}/retry",
            "POST",
            "/automations/{automation_id}/runs/{run_id}/retry",
            lambda: i10.Automations.Runs.retry("auto_1", "run_1"),
            lambda: i10.Automations.Runs.retry_async("auto_1", "run_1"),
        ),
        # Events (6)
        OperationProbe(
            "POST /events",
            "POST",
            "/events",
            lambda: i10.Events.create({"name": "user.created"}),
            lambda: i10.Events.create_async({"name": "user.created"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "GET /events",
            "GET",
            "/events",
            lambda: i10.Events.list({"limit": 10}),
            lambda: i10.Events.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "POST /events/send",
            "POST",
            "/events/send",
            lambda: i10.Events.send(
                {"event": "user.created", "email": "ada@example.com"}
            ),
            lambda: i10.Events.send_async(
                {"event": "user.created", "email": "ada@example.com"}
            ),
            expected_body_keys=frozenset({"event", "email"}),
        ),
        OperationProbe(
            "GET /events/{identifier}",
            "GET",
            "/events/{identifier}",
            lambda: i10.Events.get("evid_1"),
            lambda: i10.Events.get_async("evid_1"),
        ),
        OperationProbe(
            "PATCH /events/{identifier}",
            "PATCH",
            "/events/{identifier}",
            lambda: i10.Events.update(
                {"identifier": "evid_1", "schema": {"plan": "string"}}
            ),
            lambda: i10.Events.update_async(
                {"identifier": "evid_1", "schema": {"plan": "string"}}
            ),
            expected_body_keys=frozenset({"schema"}),
        ),
        OperationProbe(
            "DELETE /events/{identifier}",
            "DELETE",
            "/events/{identifier}",
            lambda: i10.Events.remove("evid_1"),
            lambda: i10.Events.remove_async("evid_1"),
        ),
        # Suppressions (6)
        OperationProbe(
            "POST /suppressions",
            "POST",
            "/suppressions",
            lambda: i10.Suppressions.add({"email": "ada@example.com"}),
            lambda: i10.Suppressions.add_async({"email": "ada@example.com"}),
            expected_body_keys=frozenset({"email"}),
        ),
        OperationProbe(
            "GET /suppressions",
            "GET",
            "/suppressions",
            lambda: i10.Suppressions.list({"limit": 10}),
            lambda: i10.Suppressions.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /suppressions/{suppression}",
            "GET",
            "/suppressions/{suppression}",
            lambda: i10.Suppressions.get("sup_1"),
            lambda: i10.Suppressions.get_async("sup_1"),
        ),
        OperationProbe(
            "DELETE /suppressions/{suppression}",
            "DELETE",
            "/suppressions/{suppression}",
            lambda: i10.Suppressions.remove("sup_1"),
            lambda: i10.Suppressions.remove_async("sup_1"),
        ),
        OperationProbe(
            "POST /suppressions/batch/add",
            "POST",
            "/suppressions/batch/add",
            lambda: i10.SuppressionsBatch.add({"emails": ["ada@example.com"]}),
            lambda: i10.SuppressionsBatch.add_async({"emails": ["ada@example.com"]}),
            expected_body_keys=frozenset({"emails"}),
        ),
        OperationProbe(
            "POST /suppressions/batch/remove",
            "POST",
            "/suppressions/batch/remove",
            lambda: i10.SuppressionsBatch.remove({"emails": ["ada@example.com"]}),
            lambda: i10.SuppressionsBatch.remove_async({"emails": ["ada@example.com"]}),
            expected_body_keys=frozenset({"emails"}),
        ),
        # Usage (1)
        OperationProbe(
            "GET /usage",
            "GET",
            "/usage",
            lambda: i10.Usage.get(),
            lambda: i10.Usage.get_async(),
        ),
        # Inboxes & subresources (29)
        OperationProbe(
            "POST /inboxes",
            "POST",
            "/inboxes",
            lambda: i10.Inboxes.create(
                {"name": "Support", "email_address": "support@example.com"}
            ),
            lambda: i10.Inboxes.create_async(
                {"name": "Support", "email_address": "support@example.com"}
            ),
            expected_body_keys=frozenset({"name", "email_address"}),
        ),
        OperationProbe(
            "GET /inboxes",
            "GET",
            "/inboxes",
            lambda: i10.Inboxes.list({"limit": 10}),
            lambda: i10.Inboxes.list_async({"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}",
            "GET",
            "/inboxes/{inbox_id}",
            lambda: i10.Inboxes.get("inb_1"),
            lambda: i10.Inboxes.get_async("inb_1"),
        ),
        OperationProbe(
            "PATCH /inboxes/{inbox_id}",
            "PATCH",
            "/inboxes/{inbox_id}",
            lambda: i10.Inboxes.update({"id": "inb_1", "name": "Help"}),
            lambda: i10.Inboxes.update_async({"id": "inb_1", "name": "Help"}),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /inboxes/{inbox_id}",
            "DELETE",
            "/inboxes/{inbox_id}",
            lambda: i10.Inboxes.remove("inb_1"),
            lambda: i10.Inboxes.remove_async("inb_1"),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/agent",
            "GET",
            "/inboxes/{inbox_id}/agent",
            lambda: i10.InboxAgent.get("inb_1"),
            lambda: i10.InboxAgent.get_async("inb_1"),
        ),
        OperationProbe(
            "PATCH /inboxes/{inbox_id}/agent",
            "PATCH",
            "/inboxes/{inbox_id}/agent",
            lambda: i10.InboxAgent.update(
                {"inbox_id": "inb_1", "tone": "concise_professional"}
            ),
            lambda: i10.InboxAgent.update_async(
                {"inbox_id": "inb_1", "tone": "concise_professional"}
            ),
            expected_body_keys=frozenset({"tone"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/labels",
            "GET",
            "/inboxes/{inbox_id}/labels",
            lambda: i10.InboxLabels.list("inb_1"),
            lambda: i10.InboxLabels.list_async("inb_1"),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/labels",
            "POST",
            "/inboxes/{inbox_id}/labels",
            lambda: i10.InboxLabels.create({"inbox_id": "inb_1", "name": "urgent"}),
            lambda: i10.InboxLabels.create_async(
                {"inbox_id": "inb_1", "name": "urgent"}
            ),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "PATCH /inboxes/{inbox_id}/labels/{label_id}",
            "PATCH",
            "/inboxes/{inbox_id}/labels/{label_id}",
            lambda: i10.InboxLabels.update(
                {"inbox_id": "inb_1", "id": "lbl_1", "name": "p0"}
            ),
            lambda: i10.InboxLabels.update_async(
                {"inbox_id": "inb_1", "id": "lbl_1", "name": "p0"}
            ),
            expected_body_keys=frozenset({"name"}),
        ),
        OperationProbe(
            "DELETE /inboxes/{inbox_id}/labels/{label_id}",
            "DELETE",
            "/inboxes/{inbox_id}/labels/{label_id}",
            lambda: i10.InboxLabels.remove("inb_1", "lbl_1"),
            lambda: i10.InboxLabels.remove_async("inb_1", "lbl_1"),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/threads",
            "GET",
            "/inboxes/{inbox_id}/threads",
            lambda: i10.InboxThreads.list("inb_1", {"limit": 10}),
            lambda: i10.InboxThreads.list_async("inb_1", {"limit": 10}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/threads/search",
            "GET",
            "/inboxes/{inbox_id}/threads/search",
            lambda: i10.InboxThreads.search("inb_1", {"query": "invoice"}),
            lambda: i10.InboxThreads.search_async("inb_1", {"query": "invoice"}),
            expected_query_keys=frozenset({"query"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/threads/{thread_id}",
            "GET",
            "/inboxes/{inbox_id}/threads/{thread_id}",
            lambda: i10.InboxThreads.get("inb_1", "thr_1"),
            lambda: i10.InboxThreads.get_async("inb_1", "thr_1"),
        ),
        OperationProbe(
            "PATCH /inboxes/{inbox_id}/threads/{thread_id}",
            "PATCH",
            "/inboxes/{inbox_id}/threads/{thread_id}",
            lambda: i10.InboxThreads.update(
                {"inbox_id": "inb_1", "id": "thr_1", "read": True}
            ),
            lambda: i10.InboxThreads.update_async(
                {"inbox_id": "inb_1", "id": "thr_1", "read": True}
            ),
            expected_body_keys=frozenset({"read"}),
        ),
        OperationProbe(
            "DELETE /inboxes/{inbox_id}/threads/{thread_id}",
            "DELETE",
            "/inboxes/{inbox_id}/threads/{thread_id}",
            lambda: i10.InboxThreads.remove("inb_1", "thr_1"),
            lambda: i10.InboxThreads.remove_async("inb_1", "thr_1"),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/threads/{thread_id}/labels",
            "POST",
            "/inboxes/{inbox_id}/threads/{thread_id}/labels",
            lambda: i10.InboxThreadLabels.add(
                {"inbox_id": "inb_1", "thread_id": "thr_1", "labels": ["lbl_1"]}
            ),
            lambda: i10.InboxThreadLabels.add_async(
                {"inbox_id": "inb_1", "thread_id": "thr_1", "labels": ["lbl_1"]}
            ),
            expected_body_keys=frozenset({"labels"}),
        ),
        OperationProbe(
            "PUT /inboxes/{inbox_id}/threads/{thread_id}/labels",
            "PUT",
            "/inboxes/{inbox_id}/threads/{thread_id}/labels",
            lambda: i10.InboxThreadLabels.set(
                {"inbox_id": "inb_1", "thread_id": "thr_1", "labels": ["lbl_1"]}
            ),
            lambda: i10.InboxThreadLabels.set_async(
                {"inbox_id": "inb_1", "thread_id": "thr_1", "labels": ["lbl_1"]}
            ),
            expected_body_keys=frozenset({"labels"}),
        ),
        OperationProbe(
            "DELETE /inboxes/{inbox_id}/threads/{thread_id}/labels/{label_id}",
            "DELETE",
            "/inboxes/{inbox_id}/threads/{thread_id}/labels/{label_id}",
            lambda: i10.InboxThreadLabels.remove("inb_1", "thr_1", "lbl_1"),
            lambda: i10.InboxThreadLabels.remove_async("inb_1", "thr_1", "lbl_1"),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/threads/{thread_id}/emails",
            "GET",
            "/inboxes/{inbox_id}/threads/{thread_id}/emails",
            lambda: i10.InboxThreadEmails.list("inb_1", "thr_1", {"limit": 5}),
            lambda: i10.InboxThreadEmails.list_async("inb_1", "thr_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}",
            "GET",
            "/inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}",
            lambda: i10.InboxThreadEmails.get("inb_1", "thr_1", "em_1"),
            lambda: i10.InboxThreadEmails.get_async("inb_1", "thr_1", "em_1"),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}/reply",
            "POST",
            "/inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}/reply",
            lambda: i10.InboxThreadEmails.reply(
                {
                    "inbox_id": "inb_1",
                    "thread_id": "thr_1",
                    "email_id": "em_1",
                    "text": "Thanks",
                }
            ),
            lambda: i10.InboxThreadEmails.reply_async(
                {
                    "inbox_id": "inb_1",
                    "thread_id": "thr_1",
                    "email_id": "em_1",
                    "text": "Thanks",
                }
            ),
            expected_body_keys=frozenset({"text"}),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}/forward",
            "POST",
            "/inboxes/{inbox_id}/threads/{thread_id}/emails/{email_id}/forward",
            lambda: i10.InboxThreadEmails.forward(
                {
                    "inbox_id": "inb_1",
                    "thread_id": "thr_1",
                    "email_id": "em_1",
                    "to": ["ada@example.com"],
                }
            ),
            lambda: i10.InboxThreadEmails.forward_async(
                {
                    "inbox_id": "inb_1",
                    "thread_id": "thr_1",
                    "email_id": "em_1",
                    "to": ["ada@example.com"],
                }
            ),
            expected_body_keys=frozenset({"to"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/drafts",
            "GET",
            "/inboxes/{inbox_id}/drafts",
            lambda: i10.InboxDrafts.list("inb_1", {"limit": 5}),
            lambda: i10.InboxDrafts.list_async("inb_1", {"limit": 5}),
            expected_query_keys=frozenset({"limit"}),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/drafts",
            "POST",
            "/inboxes/{inbox_id}/drafts",
            lambda: i10.InboxDrafts.create(
                {
                    "inbox_id": "inb_1",
                    "to": ["ada@example.com"],
                    "subject": "Draft",
                    "text": "Hello",
                }
            ),
            lambda: i10.InboxDrafts.create_async(
                {
                    "inbox_id": "inb_1",
                    "to": ["ada@example.com"],
                    "subject": "Draft",
                    "text": "Hello",
                }
            ),
            expected_body_keys=frozenset({"to", "subject", "text"}),
        ),
        OperationProbe(
            "GET /inboxes/{inbox_id}/drafts/{draft_id}",
            "GET",
            "/inboxes/{inbox_id}/drafts/{draft_id}",
            lambda: i10.InboxDrafts.get("inb_1", "drf_1"),
            lambda: i10.InboxDrafts.get_async("inb_1", "drf_1"),
        ),
        OperationProbe(
            "PATCH /inboxes/{inbox_id}/drafts/{draft_id}",
            "PATCH",
            "/inboxes/{inbox_id}/drafts/{draft_id}",
            lambda: i10.InboxDrafts.update(
                {"inbox_id": "inb_1", "id": "drf_1", "subject": "Edited"}
            ),
            lambda: i10.InboxDrafts.update_async(
                {"inbox_id": "inb_1", "id": "drf_1", "subject": "Edited"}
            ),
            expected_body_keys=frozenset({"subject"}),
        ),
        OperationProbe(
            "DELETE /inboxes/{inbox_id}/drafts/{draft_id}",
            "DELETE",
            "/inboxes/{inbox_id}/drafts/{draft_id}",
            lambda: i10.InboxDrafts.remove("inb_1", "drf_1"),
            lambda: i10.InboxDrafts.remove_async("inb_1", "drf_1"),
        ),
        OperationProbe(
            "POST /inboxes/{inbox_id}/drafts/{draft_id}/send",
            "POST",
            "/inboxes/{inbox_id}/drafts/{draft_id}/send",
            lambda: i10.InboxDrafts.send("inb_1", "drf_1"),
            lambda: i10.InboxDrafts.send_async("inb_1", "drf_1"),
        ),
    ]


def _resolve_ref(doc: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
    while "$ref" in schema:
        node: Any = doc
        for part in schema["$ref"][2:].split("/"):
            node = node[part.replace("~1", "/")]
        schema = node
    return schema


def _collect_schema_properties(doc: Dict[str, Any], schema: Dict[str, Any]) -> Set[str]:
    resolved = _resolve_ref(doc, schema)
    props: Set[str] = set((resolved.get("properties") or {}).keys())
    for key in ("allOf", "oneOf", "anyOf"):
        for sub in resolved.get(key, []):
            props.update(_collect_schema_properties(doc, sub))
    if "items" in resolved:
        props.update(_collect_schema_properties(doc, resolved["items"]))
    return props


def _run_all_probes(monkeypatch: Any) -> Dict[str, CapturedRequest]:
    sync_client = _RecorderSyncClient()
    async_client = _RecorderAsyncClient()
    monkeypatch.setattr(i10, "api_key", "i10_live_contract_test")
    monkeypatch.setattr(i10, "default_http_client", sync_client)
    monkeypatch.setattr(i10, "default_async_http_client", async_client)

    probes = _build_probes()
    assert len(probes) == 150
    assert len({p.spec_op for p in probes}) == 150

    captured: Dict[str, CapturedRequest] = {}
    for probe in probes:
        sync_client.last = None
        async_client.last = None
        with warnings.catch_warnings():
            if probe.deprecated_alias:
                warnings.simplefilter("ignore", DeprecationWarning)
            probe.sync_call()
            asyncio.run(probe.async_call())

        assert sync_client.last is not None, f"No sync request for {probe.spec_op}"
        assert async_client.last is not None, f"No async request for {probe.spec_op}"
        assert sync_client.last == async_client.last, (
            f"Sync/async mismatch for {probe.spec_op}: "
            f"{sync_client.last} != {async_client.last}"
        )
        req = sync_client.last
        assert (
            req.method == probe.expected_method
        ), f"Method mismatch for {probe.spec_op}"
        assert (
            _normalize_path(req.path) == probe.expected_path
        ), f"Path mismatch for {probe.spec_op}: {req.path}"
        assert (
            req.query_keys == probe.expected_query_keys
        ), f"Query keys mismatch for {probe.spec_op}: {req.query_keys}"
        assert (
            req.body_keys == probe.expected_body_keys
        ), f"Body keys mismatch for {probe.spec_op}: {req.body_keys}"
        captured[probe.spec_op] = req

    return captured


def test_all_150_operations_sync_and_async_contract(monkeypatch: Any) -> None:
    captured = _run_all_probes(monkeypatch)
    assert len(captured) == 150


def test_operations_match_openapi_spec(monkeypatch: Any) -> None:
    spec_env = os.environ.get("I10_OPENAPI_SPEC")
    if not spec_env:
        pytest.skip("Set I10_OPENAPI_SPEC to cross-check against an OpenAPI YAML file")
    spec_path = Path(spec_env)
    assert spec_path.is_file(), f"OpenAPI spec not found: {spec_path}"

    doc = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    captured = _run_all_probes(monkeypatch)

    spec_ops: Dict[str, Tuple[str, str, Dict[str, Any], Dict[str, Any]]] = {}
    for path, path_item in doc["paths"].items():
        for method in ("get", "post", "put", "patch", "delete"):
            if method in path_item:
                key = f"{method.upper()} {path}"
                spec_ops[key] = (method.upper(), path, path_item, path_item[method])

    # Every OpenAPI operation must be covered by the SDK.
    missing = set(spec_ops.keys()) - set(captured.keys())
    assert not missing, f"SDK missing OpenAPI operations: {sorted(missing)}"

    # Every non-spec SDK operation must be an explicit i10 addition.
    extra = set(captured.keys()) - set(spec_ops.keys())
    assert (
        extra == _EXTRA_I10_OPERATIONS
    ), f"Unexpected extra operations: {sorted(extra)}"

    # Verify method, path, query params, and body keys for each OpenAPI operation.
    for op_key, (method, path, path_item, operation) in spec_ops.items():
        req = captured[op_key]
        assert req.method == method, f"{op_key}: verb mismatch"
        if op_key.startswith(
            ("POST /audiences", "GET /audiences", "DELETE /audiences")
        ):
            # Audiences is a deprecated alias for Segments.
            assert _normalize_path(req.path) == path.replace("/audiences", "/segments")
        else:
            assert _normalize_path(req.path) == path, f"{op_key}: path mismatch"

        allowed_query: Set[str] = set()
        for raw_param in path_item.get("parameters", []) + operation.get(
            "parameters", []
        ):
            param = _resolve_ref(doc, raw_param)
            if param.get("in") == "query":
                allowed_query.add(param["name"])
        unknown_query = req.query_keys - allowed_query
        assert not unknown_query, f"{op_key}: unknown query keys {unknown_query}"

        req_body = operation.get("requestBody")
        if req_body:
            content = req_body.get("content", {})
            allowed_body: Set[str] = set()
            for media in content.values():
                if "schema" in media:
                    allowed_body.update(
                        _collect_schema_properties(doc, media["schema"])
                    )
            allowed_body |= _UPSTREAM_PATH_ID_IN_BODY.get(op_key, set())
            unknown_body = req.body_keys - allowed_body
            assert not unknown_body, f"{op_key}: unknown body keys {unknown_body}"
        else:
            allowed_extra = _UPSTREAM_PATH_ID_IN_BODY.get(op_key, set())
            unknown_body = req.body_keys - allowed_extra
            assert not unknown_body, f"{op_key}: unexpected body keys {unknown_body}"


def test_runtime_package_metadata_and_clean_naming() -> None:
    assert i10.__version__ == "0.1.0"
    pkg_dir = Path(__file__).resolve().parent.parent / "i10"
    forbidden = re.compile(r"re" + r"send", re.IGNORECASE)
    py_files = list(pkg_dir.rglob("*.py"))
    assert len(py_files) > 50
    for py_file in py_files:
        text = py_file.read_text(encoding="utf-8")
        assert not forbidden.search(text), f"Found forbidden name in {py_file}"


def test_omitted_options_not_sent_and_clear_nulls_preserved(monkeypatch: Any) -> None:
    sent_payloads: List[Any] = []

    class _PayloadClient(HTTPClient):
        def request(
            self,
            method: str,
            url: str,
            headers: Mapping[str, str],
            json: Optional[Union[Dict[Any, Any], List[Any]]] = None,
            files: Optional[Dict[str, Any]] = None,
            data: Optional[Dict[str, str]] = None,
        ) -> Tuple[bytes, int, Mapping[str, str]]:
            sent_payloads.append((method, url, json))
            return (
                b'{"id": "ok", "object": "ok", "data": [], "has_more": false}',
                200,
                {"content-type": "application/json"},
            )

    monkeypatch.setattr(i10, "api_key", "i10_live_test")
    monkeypatch.setattr(i10, "default_http_client", _PayloadClient())

    # Omitted optional fields on Emails.send are not sent.
    i10.Emails.send(
        {
            "from": "sender@example.com",
            "to": ["recipient@example.com"],
            "subject": "Hello",
            "text": "Plain text",
        }
    )
    assert sent_payloads[-1][2] == {
        "from": "sender@example.com",
        "to": ["recipient@example.com"],
        "subject": "Hello",
        "text": "Plain text",
    }

    # Omitted optional query parameters and None values are not sent.
    i10.Emails.list({"limit": 10, "after": None})  # type: ignore[arg-type]
    assert sent_payloads[-1][1].endswith("/emails?limit=10")

    # Explicit null to clear a value is preserved.
    i10.ContactProperties.update({"id": "prop_1", "fallback_value": None})
    assert sent_payloads[-1][2] == {"fallback_value": None}

    i10.Events.update({"identifier": "user.signed_up", "schema": None})
    assert sent_payloads[-1][2] == {"schema": None}

    i10.Broadcasts.update({"broadcast_id": "bc_1", "topic_id": None})
    assert sent_payloads[-1][2]["topic_id"] is None
