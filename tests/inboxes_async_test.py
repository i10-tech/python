import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest
from tests.inboxes_test import (DRAFT, DRAFT_ID, EMAIL_ID, INBOX, INBOX_ID,
                                LABEL_ID, SENT_EMAIL_ID, THREAD, THREAD_EMAIL,
                                THREAD_ID, THREAD_LABEL, THREAD_SUMMARY)

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10InboxesAsync(AsyncI10BaseTest):
    async def test_inboxes_create_async(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID})
        inbox: i10.Inboxes.CreateResponse = await i10.Inboxes.create_async(
            {"email_address": "support@acme.com"}
        )
        assert inbox["id"] == INBOX_ID

    async def test_should_create_inboxes_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.create_async({"email_address": "support@acme.com"})

    async def test_inboxes_list_async(self) -> None:
        self.set_mock_json({"object": "list", "has_more": False, "data": []})
        inboxes: i10.Inboxes.ListResponse = await i10.Inboxes.list_async()
        assert inboxes["object"] == "list"
        assert inboxes["data"] == []

    async def test_should_list_inboxes_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.list_async()

    async def test_inboxes_get_async(self) -> None:
        self.set_mock_json(INBOX)
        inbox: i10.Inbox = await i10.Inboxes.get_async("support@acme.com")
        assert inbox["email_address"] == "support@acme.com"

    async def test_should_get_inboxes_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.get_async(INBOX_ID)

    async def test_inboxes_update_async(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID})
        inbox: i10.Inboxes.UpdateResponse = await i10.Inboxes.update_async(
            {"id": INBOX_ID, "name": "Support"}
        )
        assert inbox["id"] == INBOX_ID

    async def test_should_update_inboxes_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.update_async({"id": INBOX_ID, "name": "Support"})

    async def test_inboxes_remove_async(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID, "deleted": True})
        removed: i10.Inboxes.RemoveResponse = await i10.Inboxes.remove_async(INBOX_ID)
        assert removed["deleted"] is True

    async def test_should_remove_inboxes_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.remove_async(INBOX_ID)


class TestI10InboxAgentAsync(AsyncI10BaseTest):
    async def test_inbox_agent_get_async(self) -> None:
        self.set_mock_json(
            {
                "object": "inbox_agent",
                "instructions": "Escalate legal threats.",
                "tone": None,
                "actions": ["draft_reply"],
            }
        )
        agent: i10.InboxAgentSettings = await i10.Inboxes.Agent.get_async(INBOX_ID)
        assert agent["actions"] == ["draft_reply"]

    async def test_should_get_inbox_agent_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Agent.get_async(INBOX_ID)

    async def test_inbox_agent_update_async(self) -> None:
        self.set_mock_json(
            {"object": "inbox_agent", "id": "a1f84a4e-6f2b-4f0a-9c1d-8a2e5b3c7d90"}
        )
        agent: i10.Inboxes.Agent.UpdateResponse = await i10.Inboxes.Agent.update_async(
            {"inbox_id": INBOX_ID, "actions": []}
        )
        assert agent["object"] == "inbox_agent"

    async def test_should_update_inbox_agent_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Agent.update_async(
                {"inbox_id": INBOX_ID, "tone": None}
            )


class TestI10InboxLabelsAsync(AsyncI10BaseTest):
    async def test_inbox_labels_list_async(self) -> None:
        self.set_mock_json({"object": "list", "data": []})
        labels: i10.Inboxes.Labels.ListResponse = await i10.Inboxes.Labels.list_async(
            INBOX_ID
        )
        assert labels["data"] == []

    async def test_should_list_inbox_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Labels.list_async(INBOX_ID)

    async def test_inbox_labels_create_async(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID})
        label: i10.Inboxes.Labels.CreateResponse = (
            await i10.Inboxes.Labels.create_async(
                {"inbox_id": INBOX_ID, "name": "Urgent"}
            )
        )
        assert label["id"] == LABEL_ID

    async def test_should_create_inbox_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Labels.create_async(
                {"inbox_id": INBOX_ID, "name": "Urgent"}
            )

    async def test_inbox_labels_update_async(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID})
        label: i10.Inboxes.Labels.UpdateResponse = (
            await i10.Inboxes.Labels.update_async(
                {"inbox_id": INBOX_ID, "id": LABEL_ID, "color": "#F76B15"}
            )
        )
        assert label["id"] == LABEL_ID

    async def test_should_update_inbox_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Labels.update_async(
                {"inbox_id": INBOX_ID, "id": LABEL_ID, "name": "Billing"}
            )

    async def test_inbox_labels_remove_async(self) -> None:
        self.set_mock_json({"object": "inbox_label", "id": LABEL_ID, "deleted": True})
        removed: i10.Inboxes.Labels.RemoveResponse = (
            await i10.Inboxes.Labels.remove_async(INBOX_ID, LABEL_ID)
        )
        assert removed["deleted"] is True

    async def test_should_remove_inbox_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Labels.remove_async(INBOX_ID, LABEL_ID)


class TestI10InboxThreadsAsync(AsyncI10BaseTest):
    async def test_inbox_threads_list_async(self) -> None:
        self.set_mock_json({"object": "list", "has_more": False, "data": [THREAD]})
        threads: i10.Inboxes.Threads.ListResponse = (
            await i10.Inboxes.Threads.list_async(INBOX_ID, {"labels": [LABEL_ID]})
        )
        assert threads["data"][0]["id"] == THREAD_ID

    async def test_should_list_inbox_threads_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.list_async(INBOX_ID)

    async def test_inbox_threads_search_async(self) -> None:
        result = dict(THREAD)
        result["matched_email_id"] = None
        self.set_mock_json({"object": "list", "has_more": False, "data": [result]})
        threads: i10.Inboxes.Threads.SearchResponse = (
            await i10.Inboxes.Threads.search_async(INBOX_ID, {"query": "refund"})
        )
        assert threads["data"][0]["matched_email_id"] is None

    async def test_should_search_inbox_threads_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.search_async(INBOX_ID)

    async def test_inbox_threads_get_async(self) -> None:
        self.set_mock_json(THREAD_SUMMARY)
        thread: i10.InboxThreadSummary = await i10.Inboxes.Threads.get_async(
            INBOX_ID, THREAD_ID
        )
        assert thread["object"] == "inbox_thread"

    async def test_should_get_inbox_threads_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.get_async(INBOX_ID, THREAD_ID)

    async def test_inbox_threads_update_async(self) -> None:
        self.set_mock_json(THREAD_SUMMARY)
        thread: i10.InboxThreadSummary = await i10.Inboxes.Threads.update_async(
            {"inbox_id": INBOX_ID, "id": THREAD_ID, "folder": "spam"}
        )
        assert thread["id"] == THREAD_ID

    async def test_should_update_inbox_threads_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.update_async(
                {"inbox_id": INBOX_ID, "id": THREAD_ID, "read": True}
            )

    async def test_inbox_threads_remove_async(self) -> None:
        self.set_mock_json(
            {"object": "inbox_thread", "id": THREAD_ID, "deleted": False}
        )
        removed: i10.Inboxes.Threads.RemoveResponse = (
            await i10.Inboxes.Threads.remove_async(INBOX_ID, THREAD_ID)
        )
        assert removed["deleted"] is False

    async def test_should_remove_inbox_threads_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.remove_async(INBOX_ID, THREAD_ID)


class TestI10InboxThreadLabelsAsync(AsyncI10BaseTest):
    async def test_inbox_thread_labels_add_async(self) -> None:
        self.set_mock_json({"object": "list", "data": [THREAD_LABEL]})
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            await i10.Inboxes.Threads.Labels.add_async(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": [LABEL_ID]}
            )
        )
        assert labels["data"] == [THREAD_LABEL]

    async def test_should_add_inbox_thread_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Labels.add_async(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": [LABEL_ID]}
            )

    async def test_inbox_thread_labels_set_async(self) -> None:
        self.set_mock_json({"object": "list", "data": [THREAD_LABEL]})
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            await i10.Inboxes.Threads.Labels.set_async(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": [LABEL_ID]}
            )
        )
        assert labels["object"] == "list"

    async def test_should_set_inbox_thread_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Labels.set_async(
                {"inbox_id": INBOX_ID, "thread_id": THREAD_ID, "labels": []}
            )

    async def test_inbox_thread_labels_remove_async(self) -> None:
        self.set_mock_json({"object": "list", "data": []})
        labels: i10.Inboxes.Threads.Labels.ListResponse = (
            await i10.Inboxes.Threads.Labels.remove_async(INBOX_ID, THREAD_ID, LABEL_ID)
        )
        assert labels["data"] == []

    async def test_should_remove_inbox_thread_labels_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Labels.remove_async(
                INBOX_ID, THREAD_ID, LABEL_ID
            )


class TestI10InboxThreadEmailsAsync(AsyncI10BaseTest):
    async def test_inbox_thread_emails_list_async(self) -> None:
        self.set_mock_json(
            {"object": "list", "has_more": False, "data": [THREAD_EMAIL]}
        )
        emails: i10.Inboxes.Threads.Emails.ListResponse = (
            await i10.Inboxes.Threads.Emails.list_async(INBOX_ID, THREAD_ID)
        )
        assert emails["data"][0]["id"] == EMAIL_ID

    async def test_should_list_inbox_thread_emails_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Emails.list_async(INBOX_ID, THREAD_ID)

    async def test_inbox_thread_emails_get_async(self) -> None:
        self.set_mock_json(THREAD_EMAIL)
        email: i10.InboxThreadEmail = await i10.Inboxes.Threads.Emails.get_async(
            INBOX_ID, THREAD_ID, EMAIL_ID
        )
        assert email["id"] == EMAIL_ID

    async def test_should_get_inbox_thread_emails_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Emails.get_async(
                INBOX_ID, THREAD_ID, EMAIL_ID
            )

    async def test_inbox_thread_emails_reply_async(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        reply: i10.Inboxes.Threads.Emails.ReplyResponse = (
            await i10.Inboxes.Threads.Emails.reply_async(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "text": "Refund issued for order 1041.",
                }
            )
        )
        assert reply["id"] == SENT_EMAIL_ID
        assert self.mock.call_count == 1

    async def test_inbox_thread_emails_reply_async_with_options(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        options: i10.Inboxes.Threads.Emails.ReplyOptions = {"idempotency_key": "k"}
        reply = await i10.Inboxes.Threads.Emails.reply_async(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "text": "Hi",
            },
            options,
        )
        assert reply["id"] == SENT_EMAIL_ID
        forward = await i10.Inboxes.Threads.Emails.forward_async(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "a@example.org",
            },
            {"idempotency_key": "k"},
        )
        assert forward["id"] == SENT_EMAIL_ID
        draft = await i10.Inboxes.Drafts.create_async(
            {"inbox_id": INBOX_ID, "text": "Hi"}, {"idempotency_key": "k"}
        )
        assert draft["id"] == SENT_EMAIL_ID
        sent = await i10.Inboxes.Drafts.send_async(
            INBOX_ID,
            DRAFT_ID,
            {"headers": {"X-Ticket-Id": "4821"}},
            {"idempotency_key": "k"},
        )
        assert sent["id"] == SENT_EMAIL_ID

    async def test_should_reply_inbox_thread_emails_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Emails.reply_async(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "html": "<p>Hi</p>",
                }
            )

    async def test_inbox_thread_emails_forward_async(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        forward: i10.Inboxes.Threads.Emails.ForwardResponse = (
            await i10.Inboxes.Threads.Emails.forward_async(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "to": ["colleague@example.org"],
                }
            )
        )
        assert forward["id"] == SENT_EMAIL_ID

    async def test_should_forward_inbox_thread_emails_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Threads.Emails.forward_async(
                {
                    "inbox_id": INBOX_ID,
                    "thread_id": THREAD_ID,
                    "email_id": EMAIL_ID,
                    "to": "colleague@example.org",
                }
            )


class TestI10InboxDraftsAsync(AsyncI10BaseTest):
    async def test_inbox_drafts_list_async(self) -> None:
        self.set_mock_json({"object": "list", "has_more": False, "data": []})
        drafts: i10.Inboxes.Drafts.ListResponse = await i10.Inboxes.Drafts.list_async(
            INBOX_ID
        )
        assert drafts["data"] == []

    async def test_should_list_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.list_async(INBOX_ID)

    async def test_inbox_drafts_create_async(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID})
        draft: i10.Inboxes.Drafts.CreateResponse = (
            await i10.Inboxes.Drafts.create_async(
                {"inbox_id": INBOX_ID, "to": "ada@example.org", "text": "Hi"}
            )
        )
        assert draft["id"] == DRAFT_ID

    async def test_should_create_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.create_async(
                {"inbox_id": INBOX_ID, "text": "Hi"}
            )

    async def test_inbox_drafts_get_async(self) -> None:
        self.set_mock_json(DRAFT)
        draft: i10.InboxDraft = await i10.Inboxes.Drafts.get_async(INBOX_ID, DRAFT_ID)
        assert draft["id"] == DRAFT_ID

    async def test_should_get_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.get_async(INBOX_ID, DRAFT_ID)

    async def test_inbox_drafts_update_async(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID})
        draft: i10.Inboxes.Drafts.UpdateResponse = (
            await i10.Inboxes.Drafts.update_async(
                {
                    "inbox_id": INBOX_ID,
                    "id": DRAFT_ID,
                    "subject": "Refund for order 1041",
                }
            )
        )
        assert draft == {"object": "inbox_draft", "id": DRAFT_ID}

    async def test_should_update_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.update_async(
                {"inbox_id": INBOX_ID, "id": DRAFT_ID, "text": None}
            )

    async def test_inbox_drafts_remove_async(self) -> None:
        self.set_mock_json({"object": "inbox_draft", "id": DRAFT_ID, "deleted": True})
        removed: i10.Inboxes.Drafts.RemoveResponse = (
            await i10.Inboxes.Drafts.remove_async(INBOX_ID, DRAFT_ID)
        )
        assert removed["deleted"] is True

    async def test_should_remove_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.remove_async(INBOX_ID, DRAFT_ID)

    async def test_inbox_drafts_send_async(self) -> None:
        self.set_mock_json({"id": SENT_EMAIL_ID})
        sent: i10.Inboxes.Drafts.SendResponse = await i10.Inboxes.Drafts.send_async(
            INBOX_ID, DRAFT_ID
        )
        assert sent["id"] == SENT_EMAIL_ID

    async def test_should_send_inbox_drafts_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Inboxes.Drafts.send_async(INBOX_ID, DRAFT_ID)


class TestInboxesAsyncPaths(AsyncI10BaseTest):
    def last_url(self) -> str:
        return str(self.mock.call_args.kwargs["url"])

    async def test_every_async_method_calls_its_path(self) -> None:
        self.set_mock_json({"object": "inbox", "id": INBOX_ID})
        api = "https://api.i10.tech"
        inbox = f"{api}/inboxes/{INBOX_ID}"
        thread = f"{inbox}/threads/{THREAD_ID}"
        email = f"{thread}/emails/{EMAIL_ID}"
        draft = f"{inbox}/drafts/{DRAFT_ID}"

        await i10.Inboxes.create_async({"email_address": "support@acme.com"})
        assert self.last_url() == f"{api}/inboxes"
        await i10.Inboxes.list_async({"limit": 1})
        assert self.last_url() == f"{api}/inboxes?limit=1"
        await i10.Inboxes.get_async("support@acme.com")
        assert self.last_url() == f"{api}/inboxes/support%40acme.com"
        await i10.Inboxes.update_async({"id": INBOX_ID, "name": "Support"})
        assert self.last_url() == inbox
        await i10.Inboxes.remove_async(INBOX_ID)
        assert self.last_url() == inbox

        await i10.Inboxes.Agent.get_async(INBOX_ID)
        assert self.last_url() == f"{inbox}/agent"
        await i10.Inboxes.Agent.update_async({"inbox_id": INBOX_ID, "tone": None})
        assert self.last_url() == f"{inbox}/agent"

        await i10.Inboxes.Labels.list_async(INBOX_ID)
        assert self.last_url() == f"{inbox}/labels"
        await i10.Inboxes.Labels.create_async({"inbox_id": INBOX_ID, "name": "Urgent"})
        assert self.last_url() == f"{inbox}/labels"
        await i10.Inboxes.Labels.update_async(
            {"inbox_id": INBOX_ID, "id": LABEL_ID, "name": "Billing"}
        )
        assert self.last_url() == f"{inbox}/labels/{LABEL_ID}"
        await i10.Inboxes.Labels.remove_async(INBOX_ID, LABEL_ID)
        assert self.last_url() == f"{inbox}/labels/{LABEL_ID}"

        await i10.Inboxes.Threads.list_async(
            INBOX_ID, {"folders": ["inbox", "sent"], "read": True}
        )
        assert self.last_url() == f"{inbox}/threads?folders=inbox%2Csent&read=true"
        await i10.Inboxes.Threads.search_async(
            INBOX_ID, {"to": ["a@example.com"], "has_attachment": False}
        )
        assert (
            self.last_url()
            == f"{inbox}/threads/search?to=a%40example.com&has_attachment=false"
        )
        await i10.Inboxes.Threads.get_async(INBOX_ID, THREAD_ID)
        assert self.last_url() == thread
        await i10.Inboxes.Threads.update_async(
            {"inbox_id": INBOX_ID, "id": THREAD_ID, "read": True}
        )
        assert self.last_url() == thread
        await i10.Inboxes.Threads.remove_async(INBOX_ID, THREAD_ID)
        assert self.last_url() == thread

        await i10.Inboxes.Threads.Emails.list_async(
            INBOX_ID, THREAD_ID, {"after": EMAIL_ID}
        )
        assert self.last_url() == f"{thread}/emails?after={EMAIL_ID}"
        await i10.Inboxes.Threads.Emails.get_async(INBOX_ID, THREAD_ID, EMAIL_ID)
        assert self.last_url() == email
        await i10.Inboxes.Threads.Emails.reply_async(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "text": "Hi",
            }
        )
        assert self.last_url() == f"{email}/reply"
        await i10.Inboxes.Threads.Emails.forward_async(
            {
                "inbox_id": INBOX_ID,
                "thread_id": THREAD_ID,
                "email_id": EMAIL_ID,
                "to": "colleague@example.org",
            }
        )
        assert self.last_url() == f"{email}/forward"

        await i10.Inboxes.Drafts.list_async(INBOX_ID, {"limit": 1})
        assert self.last_url() == f"{inbox}/drafts?limit=1"
        await i10.Inboxes.Drafts.create_async({"inbox_id": INBOX_ID, "text": "Hi"})
        assert self.last_url() == f"{inbox}/drafts"
        await i10.Inboxes.Drafts.get_async(INBOX_ID, DRAFT_ID)
        assert self.last_url() == draft
        await i10.Inboxes.Drafts.update_async(
            {"inbox_id": INBOX_ID, "id": DRAFT_ID, "text": "Hello"}
        )
        assert self.last_url() == draft
        await i10.Inboxes.Drafts.remove_async(INBOX_ID, DRAFT_ID)
        assert self.last_url() == draft
        await i10.Inboxes.Drafts.send_async(INBOX_ID, DRAFT_ID)
        assert self.last_url() == f"{draft}/send"
