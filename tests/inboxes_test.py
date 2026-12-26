from typing import Any, Callable, Dict, List, Tuple
from unittest import TestCase
from unittest.mock import create_autospec

import i10
from i10 import HTTPClient
from i10.exceptions import NoContentError
from tests.conftest import I10BaseTest

# flake8: noqa

INBOX_ID = "b3e2b2b6-3f0e-4c8e-9ad3-2f43a1e2c7f1"
LABEL_ID = "7f9c1d2e-4a6b-4c3d-8e15-9b0a7c6d5e34"
THREAD_ID = "4d8e2a1c-9b3f-4c6d-8a21-3e5f7c9c0d12"
EMAIL_ID = "5b1a9f47-2c8d-4e6f-9a03-1d2e3f4a5b60"
DRAFT_ID = "c3a1e8b4-2d5f-4a7c-9e10-6b8d7f5a4c32"
SENT_EMAIL_ID = "6a0c8e58-3d9e-4f7a-8b14-2e3f4a5b6c71"

INBOX: Dict[str, Any] = {
    "object": "inbox",
    "id": INBOX_ID,
    "name": "Customer Support",
    "email_address": "support@acme.com",
    "domain_id": "d91cd9bd-1176-453e-8fc1-35364d380206",
    "receiving_address": None,
    "from_name": "Ada from Support",
    "unread": 3,
    "drafts": 2,
    "last_received": "2026-08-05T14:03:11.229Z",
    "created_at": "2026-08-01T09:12:44.512Z",
    "updated_at": "2026-08-02T10:00:00.000Z",
}

THREAD_LABEL: Dict[str, Any] = {"id": LABEL_ID, "name": "Urgent", "color": "#E93D82"}

THREAD: Dict[str, Any] = {
    "id": THREAD_ID,
    "subject": "Refund for order 1041",
    "from": "ada@example.org",
    "to": ["support@acme.com"],
    "cc": [],
    "bcc": [],
    "labels": [THREAD_LABEL],
    "email_count": 2,
    "has_attachment": True,
    "has_draft": False,
    "read": False,
    "received_at": "2026-08-05T14:03:11.229Z",
    "folder": "inbox",
}

THREAD_SUMMARY: Dict[str, Any] = {
    "object": "inbox_thread",
    "id": THREAD_ID,
    "subject": "Refund for order 1041",
    "folder": "inbox",
    "labels": [THREAD_LABEL],
    "read": False,
}

THREAD_EMAIL: Dict[str, Any] = {
    "id": EMAIL_ID,
    "direction": "inbound",
    "from": "Ada Lovelace <ada@example.org>",
    "to": ["support@acme.com"],
    "cc": [],
    "bcc": [],
    "reply_to": ["replies@example.org"],
    "subject": "Refund for order 1041",
    "message_id": "<1041@example.org>",
    "html": "<p>Could I get a refund for order 1041?</p>",
    "text": "Could I get a refund for order 1041?",
    "attachments": [
        {
            "id": "9d4f2b81-6c3a-4e7d-8b12-0a5c6d7e8f90",
            "filename": "receipt.pdf",
            "size": 20841,
        }
    ],
    "read": False,
    "received_at": "2026-08-05T14:03:11.229Z",
}

DRAFT_ATTACHMENT: Dict[str, Any] = {
    "id": "5c1e9d2a-7b3f-4e8a-9c6d-2f0a1b3c4d5e",
    "filename": "receipt.pdf",
    "content_type": "application/pdf",
    "size": 20841,
}

DRAFT: Dict[str, Any] = {
    "object": "inbox_draft",
    "id": DRAFT_ID,
    "type": "standalone",
    "to": ["ada@example.org"],
    "cc": [],
    "bcc": [],
    "subject": "Refund for order 1041",
    "html": "<p>Refund issued for order 1041.</p>",
    "text": "Refund issued for order 1041.",
    "thread_id": None,
    "reply_to_email_id": None,
    "email_id": None,
    "created_at": "2026-08-05T14:12:04.110Z",
    "updated_at": "2026-08-05T14:12:04.110Z",
    "attachments": [DRAFT_ATTACHMENT],
}


class TestI10Inboxes(I10BaseTest):
    def test_inboxes_create(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID})
        params: i10.Inboxes.CreateParams = {
            "email_address": "support@acme.com",
            "name": "Customer Support",
            "from_name": "Ada from Support",
            "forwarding": False,
        }
        inbox: i10.Inboxes.CreateResponse = i10.Inboxes.create(params)
        assert inbox["object"] == "inbox"
        assert inbox["id"] == INBOX_ID

    def test_should_create_inboxes_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.create({"email_address": "support@acme.com"})

    def test_inboxes_list(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": INBOX_ID,
                        "name": "Customer Support",
                        "email_address": "support@acme.com",
                        "from_name": None,
                        "unread": 3,
                        "last_received": None,
                        "created_at": "2026-08-01T09:12:44.512Z",
                        "updated_at": "2026-08-02T10:00:00.000Z",
                    }
                ],
            }
        )
        inboxes: i10.Inboxes.ListResponse = i10.Inboxes.list({"limit": 10})
        assert inboxes["object"] == "list"
        assert inboxes["has_more"] is False
        assert inboxes["data"][0]["id"] == INBOX_ID
        assert inboxes["data"][0]["email_address"] == "support@acme.com"
        assert inboxes["data"][0]["from_name"] is None
        assert inboxes["data"][0]["updated_at"] == "2026-08-02T10:00:00.000Z"

    def test_should_list_inboxes_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.list()

    def test_inboxes_get(self) -> None:
        self.set_mock_json(INBOX)
        inbox: i10.Inbox = i10.Inboxes.get(INBOX_ID)
        assert inbox["object"] == "inbox"
        assert inbox["id"] == INBOX_ID
        assert inbox["receiving_address"] is None
        assert inbox["unread"] == 3
        assert inbox["drafts"] == 2
        assert inbox["updated_at"] == "2026-08-02T10:00:00.000Z"

    def test_should_get_inboxes_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.get(INBOX_ID)

    def test_inboxes_update(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID})
        params: i10.Inboxes.UpdateParams = {"id": INBOX_ID, "name": "Support"}
        inbox: i10.Inboxes.UpdateResponse = i10.Inboxes.update(params)
        assert inbox["object"] == "inbox"
        assert inbox["id"] == INBOX_ID

    def test_should_update_inboxes_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.update({"id": INBOX_ID, "name": "Support"})

    def test_inboxes_remove(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID, "deleted": True})
        removed: i10.Inboxes.RemoveResponse = i10.Inboxes.remove(INBOX_ID)
        assert removed["id"] == INBOX_ID
        assert removed["deleted"] is True

    def test_should_remove_inboxes_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.remove(INBOX_ID)


class TestI10InboxAgent(I10BaseTest):
    def test_inbox_agent_get(self) -> None:
        self.set_mock_json(
            {
                "object": "inbox_agent",
                "instructions": None,
                "tone": None,
                "actions": [],
            }
        )
        agent: i10.InboxAgentSettings = i10.Inboxes.Agent.get(INBOX_ID)
        assert agent["object"] == "inbox_agent"
        assert agent["instructions"] is None
        assert agent["actions"] == []

    def test_should_get_inbox_agent_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Agent.get(INBOX_ID)

    def test_inbox_agent_update(self) -> None:
        self.set_mock_json(
            {"object": "inbox_agent", "id": "a1f84a4e-6f2b-4f0a-9c1d-8a2e5b3c7d90"}
        )
        params: i10.Inboxes.Agent.UpdateParams = {
            "inbox_id": INBOX_ID,
            "tone": "concise_casual",
            "actions": ["draft_reply", "archive", "move_to_trash"],
        }
        agent: i10.Inboxes.Agent.UpdateResponse = i10.Inboxes.Agent.update(params)
        assert agent["object"] == "inbox_agent"
        assert agent["id"] == "a1f84a4e-6f2b-4f0a-9c1d-8a2e5b3c7d90"

    def test_should_update_inbox_agent_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Agent.update({"inbox_id": INBOX_ID, "tone": None})


class TestI10InboxLabels(I10BaseTest):
    def test_inbox_labels_list(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "data": [
                    {
                        "id": LABEL_ID,
                        "name": "Urgent",
                        "color": "#E93D82",
                        "created_at": "2026-08-05T14:07:42.881Z",
                    }
                ],
            }
        )
        labels: i10.Inboxes.Labels.ListResponse = i10.Inboxes.Labels.list(INBOX_ID)
        assert labels["object"] == "list"
        assert labels["data"][0]["id"] == LABEL_ID
        assert labels["data"][0]["color"] == "#E93D82"

    def test_should_list_inbox_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Labels.list(INBOX_ID)

    def test_inbox_labels_create(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID})
        params: i10.Inboxes.Labels.CreateParams = {
            "inbox_id": INBOX_ID,
            "name": "Urgent",
            "color": "#E93D82",
        }
        label: i10.Inboxes.Labels.CreateResponse = i10.Inboxes.Labels.create(params)
        assert label["object"] == "inbox_label"
        assert label["id"] == LABEL_ID

    def test_should_create_inbox_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Labels.create({"inbox_id": INBOX_ID, "name": "Urgent"})

    def test_inbox_labels_update(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID})
        params: i10.Inboxes.Labels.UpdateParams = {
            "inbox_id": INBOX_ID,
            "id": LABEL_ID,
            "name": "Billing",
            "color": "#F76B15",
        }
        label: i10.Inboxes.Labels.UpdateResponse = i10.Inboxes.Labels.update(params)
        assert label["object"] == "inbox_label"
        assert label["id"] == LABEL_ID

    def test_should_update_inbox_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Labels.update(
                {"inbox_id": INBOX_ID, "id": LABEL_ID, "name": "Billing"}
            )

    def test_inbox_labels_remove(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID, "deleted": True})
        removed: i10.Inboxes.Labels.RemoveResponse = i10.Inboxes.Labels.remove(
            INBOX_ID, LABEL_ID
        )
        assert removed["id"] == LABEL_ID
        assert removed["deleted"] is True

    def test_should_remove_inbox_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Labels.remove(INBOX_ID, LABEL_ID)


class TestI10InboxThreads(I10BaseTest):
    def test_inbox_threads_list(self) -> None:
        self.set_mock_json({"object": "list", "has_more": True, "data": [THREAD]})
        params: i10.Inboxes.Threads.ListParams = {
            "folders": ["inbox", "sent"],
            "read": False,
            "limit": 10,
        }
        threads: i10.Inboxes.Threads.ListResponse = i10.Inboxes.Threads.list(
            INBOX_ID, params
        )
        assert threads["object"] == "list"
        assert threads["has_more"] is True
        thread = threads["data"][0]
        assert thread["id"] == THREAD_ID
        assert thread["from"] == "ada@example.org"
        assert thread["labels"][0]["color"] == "#E93D82"
        assert thread["folder"] == "inbox"

    def test_should_list_inbox_threads_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.list(INBOX_ID)

    def test_inbox_threads_search(self) -> None:
        result = dict(THREAD)
        result["matched_email_id"] = EMAIL_ID
        self.set_mock_json({"object": "list", "has_more": False, "data": [result]})
        params: i10.Inboxes.Threads.SearchParams = {
            "query": "invoice -draft",
            "has_attachment": True,
        }
        threads: i10.Inboxes.Threads.SearchResponse = i10.Inboxes.Threads.search(
            INBOX_ID, params
        )
        assert threads["object"] == "list"
        match = threads["data"][0]
        assert match["matched_email_id"] == EMAIL_ID
        assert "highlights" not in match

    def test_should_search_inbox_threads_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.search(INBOX_ID)

    def test_inbox_threads_get(self) -> None:
        self.set_mock_json(THREAD_SUMMARY)
        thread: i10.InboxThreadSummary = i10.Inboxes.Threads.get(INBOX_ID, THREAD_ID)
        assert thread["object"] == "inbox_thread"
        assert thread["id"] == THREAD_ID
        assert thread["read"] is False

    def test_should_get_inbox_threads_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.get(INBOX_ID, THREAD_ID)

    def test_inbox_threads_update(self) -> None:
        summary = dict(THREAD_SUMMARY)
        summary["folder"] = "archive"
        summary["read"] = True
        self.set_mock_json(summary)
        params: i10.Inboxes.Threads.UpdateParams = {
            "inbox_id": INBOX_ID,
            "id": THREAD_ID,
            "read": True,
            "folder": "archive",
        }
        thread: i10.InboxThreadSummary = i10.Inboxes.Threads.update(params)
        assert thread["folder"] == "archive"
        assert thread["read"] is True

    def test_should_update_inbox_threads_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.update(
                {"inbox_id": INBOX_ID, "id": THREAD_ID, "read": True}
            )

    def test_inbox_threads_remove(self) -> None:
        self.set_mock_json({"object": "inbox_thread", "id": THREAD_ID, "deleted": True})
        removed: i10.Inboxes.Threads.RemoveResponse = i10.Inboxes.Threads.remove(
            INBOX_ID, THREAD_ID
        )
        assert removed["id"] == THREAD_ID
        assert removed["deleted"] is True

    def test_should_remove_inbox_threads_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.remove(INBOX_ID, THREAD_ID)


class TestI10InboxThreadLabels(I10BaseTest):
    def test_inbox_thread_labels_add(self) -> None:
        self.set_mock_json({"object": "list", "data": [THREAD_LABEL]})
        params: i10.Inboxes.Threads.Labels.AddParams = {
            "inbox_id": INBOX_ID,
            "thread_id": THREAD_ID,
            "labels": [LABEL_ID],
        }
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            i10.Inboxes.Threads.Labels.add(params)
        )
        assert labels["object"] == "list"
        assert labels["data"] == [THREAD_LABEL]

    def test_should_add_inbox_thread_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Labels.add(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": [LABEL_ID]}
            )

    def test_inbox_thread_labels_set(self) -> None:
        self.set_mock_json({"object": "list", "data": []})
        params: i10.Inboxes.Threads.Labels.SetParams = {
            "inbox_id": INBOX_ID,
            "thread_id": THREAD_ID,
            "labels": [],
        }
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            i10.Inboxes.Threads.Labels.set(params)
        )
        assert labels["data"] == []

    def test_should_set_inbox_thread_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Labels.set(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": []}
            )

    def test_inbox_thread_labels_remove(self) -> None:
        self.set_mock_json({"object": "list", "data": []})
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            i10.Inboxes.Threads.Labels.remove(INBOX_ID, THREAD_ID, LABEL_ID)
        )
        assert labels["object"] == "list"
        assert labels["data"] == []

    def test_should_remove_inbox_thread_labels_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Labels.remove(INBOX_ID, THREAD_ID, LABEL_ID)


class TestI10InboxThreadEmails(I10BaseTest):
    def test_inbox_thread_emails_list(self) -> None:
        self.set_mock_json(
            {"object": "list", "has_more": False, "data": [THREAD_EMAIL]}
        )
        emails: i10.Inboxes.Threads.Emails.ListResponse = (
            i10.Inboxes.Threads.Emails.list(INBOX_ID, THREAD_ID, {"limit": 5})
        )
        assert emails["object"] == "list"
        email = emails["data"][0]
        assert email["id"] == EMAIL_ID
        assert email["from"] == "Ada Lovelace <ada@example.org>"
        assert email["attachments"][0]["filename"] == "receipt.pdf"

    def test_should_list_inbox_thread_emails_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Emails.list(INBOX_ID, THREAD_ID)

    def test_inbox_thread_emails_get(self) -> None:
        self.set_mock_json(THREAD_EMAIL)
        email: i10.InboxThreadEmail = i10.Inboxes.Threads.Emails.get(
            INBOX_ID, THREAD_ID, EMAIL_ID
        )
        assert email["id"] == EMAIL_ID
        assert email["direction"] == "inbound"
        assert email["reply_to"] == ["replies@example.org"]

    def test_should_get_inbox_thread_emails_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Emails.get(INBOX_ID, THREAD_ID, EMAIL_ID)

    def test_inbox_thread_emails_reply(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        params: i10.Inboxes.Threads.Emails.ReplyParams = {
            "inbox_id": INBOX_ID,
            "thread_id": THREAD_ID,
            "email_id": EMAIL_ID,
            "text": "Refund issued for order 1041.",
            "reply_all": True,
            "attachments": [{"filename": "note.txt", "content": "aGVsbG8="}],
        }
        reply: i10.Inboxes.Threads.Emails.ReplyResponse = (
            i10.Inboxes.Threads.Emails.reply(params)
        )
        assert reply["id"] == SENT_EMAIL_ID

    def test_should_reply_inbox_thread_emails_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Emails.reply(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "text": "Hi",
                }
            )

    def test_inbox_thread_emails_forward(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        params: i10.Inboxes.Threads.Emails.ForwardParams = {
            "inbox_id": INBOX_ID,
            "thread_id": THREAD_ID,
            "email_id": EMAIL_ID,
            "to": ["colleague@example.org"],
            "text": "Flagging this refund request for you.",
        }
        forward: i10.Inboxes.Threads.Emails.ForwardResponse = (
            i10.Inboxes.Threads.Emails.forward(params)
        )
        assert forward["id"] == SENT_EMAIL_ID

    def test_should_forward_inbox_thread_emails_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Threads.Emails.forward(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "to": "colleague@example.org",
                }
            )


class TestI10InboxDrafts(I10BaseTest):
    def test_inbox_drafts_list(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": DRAFT_ID,
                        "type": "standalone",
                        "to": ["ada@example.org"],
                        "cc": [],
                        "bcc": [],
                        "subject": "Refund for order 1041",
                        "snippet": "Refund issued for order 1041.",
                        "thread_id": None,
                        "reply_to_email_id": None,
                        "updated_at": "2026-08-05T14:12:04.110Z",
                        "attachments": [],
                    }
                ],
            }
        )
        drafts: i10.Inboxes.Drafts.ListResponse = i10.Inboxes.Drafts.list(INBOX_ID)
        assert drafts["object"] == "list"
        assert drafts["data"][0]["id"] == DRAFT_ID
        assert drafts["data"][0]["snippet"] == "Refund issued for order 1041."
        assert drafts["data"][0]["attachments"] == []

    def test_should_list_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.list(INBOX_ID)

    def test_inbox_drafts_create(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID})
        params: i10.Inboxes.Drafts.CreateParams = {
            "inbox_id": INBOX_ID,
            "to": ["ada@example.org"],
            "subject": "Refund for order 1041",
            "text": "Refund issued for order 1041.",
            "attachments": [
                {
                    "content": "aGVsbG8=",
                    "filename": "note.txt",
                    "content_type": "text/plain",
                }
            ],
        }
        draft: i10.Inboxes.Drafts.CreateResponse = i10.Inboxes.Drafts.create(params)
        assert draft["object"] == "inbox_draft"
        assert draft["id"] == DRAFT_ID

    def test_should_create_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.create({"inbox_id": INBOX_ID, "text": "Hi"})

    def test_inbox_drafts_get(self) -> None:
        self.set_mock_json(DRAFT)
        draft: i10.InboxDraft = i10.Inboxes.Drafts.get(INBOX_ID, DRAFT_ID)
        assert draft["object"] == "inbox_draft"
        assert draft["id"] == DRAFT_ID
        assert draft["type"] == "standalone"
        assert draft["email_id"] is None
        assert draft["attachments"][0]["content_type"] == "application/pdf"
        assert draft["attachments"][0]["size"] == 20841

    def test_should_get_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.get(INBOX_ID, DRAFT_ID)

    def test_inbox_drafts_update(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID})
        params: i10.Inboxes.Drafts.UpdateParams = {
            "inbox_id": INBOX_ID,
            "id": DRAFT_ID,
            "text": "Refund issued for order 1041.",
            "cc": None,
        }
        draft: i10.Inboxes.Drafts.UpdateResponse = i10.Inboxes.Drafts.update(params)
        assert draft == {"object": "inbox_draft", "id": DRAFT_ID}

    def test_should_update_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.update(
                {"inbox_id": INBOX_ID, "id": DRAFT_ID, "subject": None}
            )

    def test_inbox_drafts_remove(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID, "deleted": True})
        removed: i10.Inboxes.Drafts.RemoveResponse = i10.Inboxes.Drafts.remove(
            INBOX_ID, DRAFT_ID
        )
        assert removed["id"] == DRAFT_ID
        assert removed["deleted"] is True

    def test_should_remove_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.remove(INBOX_ID, DRAFT_ID)

    def test_inbox_drafts_send(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        sent: i10.Inboxes.Drafts.SendResponse = i10.Inboxes.Drafts.send(
            INBOX_ID, DRAFT_ID
        )
        assert sent["id"] == SENT_EMAIL_ID

    def test_should_send_inbox_drafts_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID)


def _invalid_draft_attachments() -> List[i10.Inboxes.Drafts.DraftAttachmentParams]:
    """Checked by mypy: each entry must stay a type error."""
    return [
        {"filename": "note.txt"},  # type: ignore[list-item]
        {"content": "aGVsbG8=", "filename": "note.txt"},  # type: ignore[list-item]
        {  # type: ignore[list-item]
            "content": "aGVsbG8=",
            "path": "https://example.com/invoice.pdf",
            "filename": "note.txt",
            "content_type": "text/plain",
        },
    ]


class TestInboxesRequest(TestCase):
    def setUp(self) -> None:
        i10.api_key = "i10_live_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.name = "mock"
        self.mock_client.request.return_value = (
            b'{"object": "inbox", "id": "b3e2b2b6-3f0e-4c8e-9ad3-2f43a1e2c7f1"}',
            200,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = i10.default_http_client
        i10.default_http_client = self.mock_client

    def tearDown(self) -> None:
        i10.default_http_client = self.previous_http_client

    def last_request(self) -> Dict[str, Any]:
        _, kwargs = self.mock_client.request.call_args
        return dict(kwargs)

    def test_create_posts_the_params(self) -> None:
        i10.Inboxes.create({"email_address": "support@acme.com", "forwarding": True})
        req = self.last_request()
        assert req["method"] == "post"
        assert req["url"] == "https://api.i10.tech/inboxes"
        assert req["json"] == {"email_address": "support@acme.com", "forwarding": True}

    def test_list_adds_the_pagination_query(self) -> None:
        i10.Inboxes.list({"limit": 2, "after": INBOX_ID})
        req = self.last_request()
        assert req["method"] == "get"
        assert req["url"] == f"https://api.i10.tech/inboxes?limit=2&after={INBOX_ID}"

    def test_get_encodes_an_email_address(self) -> None:
        i10.Inboxes.get("support@acme.com")
        assert (
            self.last_request()["url"]
            == "https://api.i10.tech/inboxes/support%40acme.com"
        )

    def test_update_keeps_the_id_out_of_the_body(self) -> None:
        i10.Inboxes.update({"id": INBOX_ID, "from_name": ""})
        req = self.last_request()
        assert req["method"] == "patch"
        assert req["url"] == f"https://api.i10.tech/inboxes/{INBOX_ID}"
        assert req["json"] == {"from_name": ""}

    def test_remove_deletes_the_inbox(self) -> None:
        i10.Inboxes.remove(INBOX_ID)
        req = self.last_request()
        assert req["method"] == "delete"
        assert req["url"] == f"https://api.i10.tech/inboxes/{INBOX_ID}"

    def test_agent_get_and_update(self) -> None:
        i10.Inboxes.Agent.get(INBOX_ID)
        assert (
            self.last_request()["url"]
            == f"https://api.i10.tech/inboxes/{INBOX_ID}/agent"
        )

        i10.Inboxes.Agent.update(
            {"inbox_id": INBOX_ID, "instructions": None, "actions": []}
        )
        req = self.last_request()
        assert req["method"] == "patch"
        assert req["url"] == f"https://api.i10.tech/inboxes/{INBOX_ID}/agent"
        assert req["json"] == {"instructions": None, "actions": []}

    def test_every_inbox_route_encodes_an_email_address(self) -> None:
        base = "https://api.i10.tech/inboxes/support%40acme.com"
        calls: List[Tuple[Callable[[], Any], str]] = [
            (lambda: i10.Inboxes.update({"id": "support@acme.com", "name": "S"}), ""),
            (lambda: i10.Inboxes.remove("support@acme.com"), ""),
            (lambda: i10.Inboxes.Agent.get("support@acme.com"), "/agent"),
            (
                lambda: i10.Inboxes.Agent.update(
                    {"inbox_id": "support@acme.com", "tone": None}
                ),
                "/agent",
            ),
            (lambda: i10.Inboxes.Labels.list("support@acme.com"), "/labels"),
            (
                lambda: i10.Inboxes.Labels.create(
                    {"inbox_id": "support@acme.com", "name": "Urgent"}
                ),
                "/labels",
            ),
            (
                lambda: i10.Inboxes.Labels.update(
                    {"inbox_id": "support@acme.com", "id": LABEL_ID, "name": "U"}
                ),
                f"/labels/{LABEL_ID}",
            ),
            (
                lambda: i10.Inboxes.Labels.remove("support@acme.com", LABEL_ID),
                f"/labels/{LABEL_ID}",
            ),
            (lambda: i10.Inboxes.Threads.list("support@acme.com"), "/threads"),
            (
                lambda: i10.Inboxes.Threads.search("support@acme.com"),
                "/threads/search",
            ),
            (
                lambda: i10.Inboxes.Threads.get("support@acme.com", THREAD_ID),
                f"/threads/{THREAD_ID}",
            ),
            (
                lambda: i10.Inboxes.Threads.update(
                    {"inbox_id": "support@acme.com", "id": THREAD_ID, "read": True}
                ),
                f"/threads/{THREAD_ID}",
            ),
            (
                lambda: i10.Inboxes.Threads.remove("support@acme.com", THREAD_ID),
                f"/threads/{THREAD_ID}",
            ),
            (
                lambda: i10.Inboxes.Threads.Labels.add(
                    {
                        "inbox_id": "support@acme.com",
                        "thread_id": THREAD_ID,
                        "labels": [LABEL_ID],
                    }
                ),
                f"/threads/{THREAD_ID}/labels",
            ),
            (
                lambda: i10.Inboxes.Threads.Emails.list("support@acme.com", THREAD_ID),
                f"/threads/{THREAD_ID}/emails",
            ),
            (
                lambda: i10.Inboxes.Threads.Emails.reply(
                    {
                        "inbox_id": "support@acme.com",
                        "thread_id": THREAD_ID,
                        "email_id": EMAIL_ID,
                        "text": "Hi",
                    }
                ),
                f"/threads/{THREAD_ID}/emails/{EMAIL_ID}/reply",
            ),
            (lambda: i10.Inboxes.Drafts.list("support@acme.com"), "/drafts"),
            (
                lambda: i10.Inboxes.Drafts.create(
                    {"inbox_id": "support@acme.com", "text": "Hi"}
                ),
                "/drafts",
            ),
            (
                lambda: i10.Inboxes.Drafts.send("support@acme.com", DRAFT_ID),
                f"/drafts/{DRAFT_ID}/send",
            ),
        ]
        for call, suffix in calls:
            call()
            assert self.last_request()["url"] == f"{base}{suffix}"

    def test_labels_paths_and_bodies(self) -> None:
        base = f"https://api.i10.tech/inboxes/{INBOX_ID}/labels"
        i10.Inboxes.Labels.list(INBOX_ID)
        assert self.last_request()["url"] == base

        i10.Inboxes.Labels.create({"inbox_id": INBOX_ID, "name": "Urgent"})
        req = self.last_request()
        assert (req["method"], req["url"], req["json"]) == (
            "post",
            base,
            {"name": "Urgent"},
        )

        i10.Inboxes.Labels.update(
            {"inbox_id": INBOX_ID, "id": LABEL_ID, "color": "#F76B15"}
        )
        req = self.last_request()
        assert (req["method"], req["url"], req["json"]) == (
            "patch",
            f"{base}/{LABEL_ID}",
            {"color": "#F76B15"},
        )

        i10.Inboxes.Labels.remove(INBOX_ID, LABEL_ID)
        req = self.last_request()
        assert (req["method"], req["url"]) == ("delete", f"{base}/{LABEL_ID}")

    def test_threads_list_joins_lists_and_lowercases_booleans(self) -> None:
        i10.Inboxes.Threads.list(
            INBOX_ID,
            {"folders": ["inbox", "sent"], "labels": [LABEL_ID], "read": False},
        )
        assert self.last_request()["url"] == (
            f"https://api.i10.tech/inboxes/{INBOX_ID}/threads"
            f"?folders=inbox%2Csent&labels={LABEL_ID}&read=false"
        )

    def test_threads_list_leaves_out_empty_lists(self) -> None:
        i10.Inboxes.Threads.list(INBOX_ID, {"folders": [], "labels": [], "limit": 5})
        assert (
            self.last_request()["url"]
            == f"https://api.i10.tech/inboxes/{INBOX_ID}/threads?limit=5"
        )

    def test_threads_search_builds_the_query(self) -> None:
        params: i10.Inboxes.Threads.SearchParams = {
            "query": "invoice -draft",
            "from": ["isabella@example.com", "carolina@example.com"],
            "has_attachment": True,
            "start_date": "2026-09-01",
        }
        i10.Inboxes.Threads.search(INBOX_ID, params)
        assert self.last_request()["url"] == (
            f"https://api.i10.tech/inboxes/{INBOX_ID}/threads/search"
            "?query=invoice+-draft"
            "&from=isabella%40example.com%2Ccarolina%40example.com"
            "&has_attachment=true&start_date=2026-09-01"
        )

    def test_threads_get_update_and_remove(self) -> None:
        url = f"https://api.i10.tech/inboxes/{INBOX_ID}/threads/{THREAD_ID}"
        i10.Inboxes.Threads.get(INBOX_ID, THREAD_ID)
        assert self.last_request()["url"] == url

        i10.Inboxes.Threads.update(
            {"inbox_id": INBOX_ID, "id": THREAD_ID, "folder": "archive"}
        )
        req = self.last_request()
        assert (req["method"], req["url"]) == ("patch", url)
        assert req["json"] == {"folder": "archive"}

        i10.Inboxes.Threads.remove(INBOX_ID, THREAD_ID)
        req = self.last_request()
        assert (req["method"], req["url"]) == ("delete", url)

    def test_thread_labels_paths_and_bodies(self) -> None:
        base = f"https://api.i10.tech/inboxes/{INBOX_ID}/threads/{THREAD_ID}/labels"
        i10.Inboxes.Threads.Labels.add(
            {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": [LABEL_ID]}
        )
        req = self.last_request()
        assert (req["method"], req["url"], req["json"]) == (
            "post",
            base,
            {"labels": [LABEL_ID]},
        )

        i10.Inboxes.Threads.Labels.set(
            {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": []}
        )
        req = self.last_request()
        assert (req["method"], req["url"], req["json"]) == ("put", base, {"labels": []})

        i10.Inboxes.Threads.Labels.remove(INBOX_ID, THREAD_ID, LABEL_ID)
        req = self.last_request()
        assert (req["method"], req["url"]) == ("delete", f"{base}/{LABEL_ID}")

    def test_thread_emails_paths_and_bodies(self) -> None:
        base = f"https://api.i10.tech/inboxes/{INBOX_ID}/threads/{THREAD_ID}/emails"
        i10.Inboxes.Threads.Emails.list(INBOX_ID, THREAD_ID, {"before": EMAIL_ID})
        assert self.last_request()["url"] == f"{base}?before={EMAIL_ID}"

        i10.Inboxes.Threads.Emails.get(INBOX_ID, THREAD_ID, EMAIL_ID)
        assert self.last_request()["url"] == f"{base}/{EMAIL_ID}"

        attachment: i10.Attachment = {"filename": "note.txt", "content": "aGVsbG8="}
        i10.Inboxes.Threads.Emails.reply(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "html": "<p>Done.</p>",
                "reply_all": True,
                "attachments": [attachment],
            }
        )
        req = self.last_request()
        assert (req["method"], req["url"]) == ("post", f"{base}/{EMAIL_ID}/reply")
        assert req["json"] == {
            "html": "<p>Done.</p>",
            "reply_all": True,
            "attachments": [attachment],
        }

        i10.Inboxes.Threads.Emails.forward(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "colleague@example.org",
            }
        )
        req = self.last_request()
        assert (req["method"], req["url"]) == ("post", f"{base}/{EMAIL_ID}/forward")
        assert req["json"] == {"to": "colleague@example.org"}

    def test_drafts_paths_and_bodies(self) -> None:
        base = f"https://api.i10.tech/inboxes/{INBOX_ID}/drafts"
        i10.Inboxes.Drafts.list(INBOX_ID, {"limit": 1})
        assert self.last_request()["url"] == f"{base}?limit=1"

        i10.Inboxes.Drafts.create(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "reply_to_email_id": EMAIL_ID,
                "to": [],
            }
        )
        req = self.last_request()
        assert (req["method"], req["url"]) == ("post", base)
        assert req["json"] == {
            "thread_id": THREAD_ID,
            "reply_to_email_id": EMAIL_ID,
            "to": [],
        }

        i10.Inboxes.Drafts.get(INBOX_ID, DRAFT_ID)
        assert self.last_request()["url"] == f"{base}/{DRAFT_ID}"

        i10.Inboxes.Drafts.update({"inbox_id": INBOX_ID, "id": DRAFT_ID, "to": None})
        req = self.last_request()
        assert (req["method"], req["url"], req["json"]) == (
            "patch",
            f"{base}/{DRAFT_ID}",
            {"to": None},
        )

        attachment = i10.InboxDrafts.AttachmentParams(
            content="aGVsbG8=",
            filename="note.txt",
            content_type="text/plain",
        )
        i10.Inboxes.Drafts.create(
            {"inbox_id": INBOX_ID, "to": "ada@example.org", "attachments": [attachment]}
        )
        assert self.last_request()["json"] == {
            "to": "ada@example.org",
            "attachments": [attachment],
        }

        path_attachment: i10.Inboxes.Drafts.DraftAttachmentParams = {
            "path": "https://example.com/invoice.pdf",
            "filename": "invoice.pdf",
        }
        i10.Inboxes.Drafts.create(
            {"inbox_id": INBOX_ID, "attachments": [path_attachment]}
        )
        assert self.last_request()["json"] == {"attachments": [path_attachment]}

        typed_path_attachment: i10.Inboxes.Drafts.DraftAttachmentParams = {
            "path": "https://example.com/invoice.pdf",
            "filename": "invoice.pdf",
            "content_type": "application/pdf",
        }
        i10.Inboxes.Drafts.update(
            {
                "inbox_id": INBOX_ID,
                "id": DRAFT_ID,
                "attachments": [typed_path_attachment],
            }
        )
        assert self.last_request()["json"] == {"attachments": [typed_path_attachment]}

        i10.Inboxes.Drafts.update(
            {"inbox_id": INBOX_ID, "id": DRAFT_ID, "attachments": []}
        )
        assert self.last_request()["json"] == {"attachments": []}

        i10.Inboxes.Drafts.update(
            {"inbox_id": INBOX_ID, "id": DRAFT_ID, "attachments": None}
        )
        assert self.last_request()["json"] == {"attachments": None}

        i10.Inboxes.Drafts.remove(INBOX_ID, DRAFT_ID)
        req = self.last_request()
        assert (req["method"], req["url"]) == ("delete", f"{base}/{DRAFT_ID}")

        i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID)
        req = self.last_request()
        assert (req["method"], req["url"]) == ("post", f"{base}/{DRAFT_ID}/send")

    def test_nullable_params_are_sent_as_null(self) -> None:
        nulls = {"cc": None, "bcc": None, "headers": None, "attachments": None}
        i10.Inboxes.Threads.Emails.reply(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "text": "Hi",
                "cc": None,
                "bcc": None,
                "headers": None,
                "attachments": None,
            }
        )
        assert self.last_request()["json"] == {"text": "Hi", **nulls}

        i10.Inboxes.Threads.Emails.forward(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "colleague@example.org",
                "cc": None,
                "bcc": None,
                "headers": None,
                "attachments": None,
            }
        )
        assert self.last_request()["json"] == {"to": "colleague@example.org", **nulls}

        i10.Inboxes.Drafts.create({"inbox_id": INBOX_ID, "attachments": None})
        assert self.last_request()["json"] == {"attachments": None}

        i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID, {"headers": None})
        assert self.last_request()["json"] == {"headers": None}

    def test_sending_methods_send_the_idempotency_key(self) -> None:
        i10.Inboxes.Threads.Emails.reply(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "text": "Hi",
            },
            {"idempotency_key": "reply-1"},
        )
        assert self.last_request()["headers"]["Idempotency-Key"] == "reply-1"

        i10.Inboxes.Threads.Emails.forward(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "colleague@example.org",
            },
            {"idempotency_key": "forward-1"},
        )
        assert self.last_request()["headers"]["Idempotency-Key"] == "forward-1"

        i10.Inboxes.Drafts.create(
            {"inbox_id": INBOX_ID, "text": "Hi"}, {"idempotency_key": "create-1"}
        )
        req = self.last_request()
        assert req["headers"]["Idempotency-Key"] == "create-1"
        assert req["json"] == {"text": "Hi"}

        i10.Inboxes.Drafts.send(
            INBOX_ID, DRAFT_ID, options={"idempotency_key": "send-1"}
        )
        assert self.last_request()["headers"]["Idempotency-Key"] == "send-1"

        i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID)
        assert "Idempotency-Key" not in self.last_request()["headers"]

    def test_sending_methods_send_custom_headers(self) -> None:
        headers = {"X-Ticket-Id": "4821"}
        i10.Inboxes.Threads.Emails.reply(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "text": "Hi",
                "headers": headers,
            }
        )
        assert self.last_request()["json"] == {"text": "Hi", "headers": headers}

        i10.Inboxes.Threads.Emails.forward(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "colleague@example.org",
                "headers": headers,
            }
        )
        assert self.last_request()["json"] == {
            "to": "colleague@example.org",
            "headers": headers,
        }

        i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID, {"headers": headers})
        req = self.last_request()
        assert (
            req["url"]
            == f"https://api.i10.tech/inboxes/{INBOX_ID}/drafts/{DRAFT_ID}/send"
        )
        assert req["json"] == {"headers": headers}

        i10.Inboxes.Drafts.send(INBOX_ID, DRAFT_ID)
        assert self.last_request()["json"] == {}
