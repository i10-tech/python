import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10ContactSegmentsAsync(AsyncI10BaseTest):
    async def test_contact_segments_add_async(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-123"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        response = await i10.Contacts.Segments.add_async(params)
        assert response["id"] == "contact-segment-id-123"

    async def test_contact_segments_add_async_with_email(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "email": "test@example.com",
        }
        response = await i10.Contacts.Segments.add_async(params)
        assert response["id"] == "contact-segment-id-456"

    async def test_contact_segments_add_async_encodes_email_identifier(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "email": "team/a?b@example.com",
        }
        response = await i10.Contacts.Segments.add_async(params)
        assert response["id"] == "contact-segment-id-456"
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments/segment-123"
        )

    async def test_contact_segments_add_async_raises_without_identifier(self) -> None:
        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
        }
        with pytest.raises(ValueError) as exc_info:
            await i10.Contacts.Segments.add_async(params)
        assert "Either contact_id or email must be provided" in str(exc_info.value)

    async def test_should_add_contact_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Contacts.Segments.add_async(params)

    async def test_contact_segments_remove_async(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-123", "deleted": True})

        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        response = await i10.Contacts.Segments.remove_async(params)
        assert response["id"] == "contact-segment-id-123"
        assert response["deleted"] is True

    async def test_contact_segments_remove_async_encodes_email_identifier(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456", "deleted": True})

        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "email": "team/a?b@example.com",
        }
        response = await i10.Contacts.Segments.remove_async(params)
        assert response["deleted"] is True
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments/segment-123"
        )

    async def test_contact_segments_remove_async_raises_without_identifier(
        self,
    ) -> None:
        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
        }
        with pytest.raises(ValueError) as exc_info:
            await i10.Contacts.Segments.remove_async(params)
        assert "Either contact_id or email must be provided" in str(exc_info.value)

    async def test_should_remove_contact_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Contacts.Segments.remove_async(params)

    async def test_contact_segments_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "segment-1",
                        "name": "Segment 1",
                        "created_at": "2023-10-06 22:59:55.977+00",
                    },
                    {
                        "id": "segment-2",
                        "name": "Segment 2",
                        "created_at": "2023-10-07 22:59:55.977+00",
                    },
                ],
            }
        )

        params: i10.ContactSegments.ListParams = {
            "contact_id": "contact-123",
        }
        response: i10.ContactSegments.ListContactSegmentsResponse = (
            await i10.Contacts.Segments.list_async(params)
        )
        assert response["object"] == "list"
        assert response["has_more"] is False
        assert len(response["data"]) == 2
        assert response["data"][0]["id"] == "segment-1"
        assert response["data"][1]["id"] == "segment-2"

    async def test_contact_segments_list_async_encodes_email_identifier(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [],
            }
        )

        params: i10.ContactSegments.ListParams = {
            "email": "team/a?b@example.com",
        }
        response = await i10.Contacts.Segments.list_async(params)
        assert response["has_more"] is False
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments"
        )

    async def test_contact_segments_list_async_raises_without_identifier(self) -> None:
        params: i10.ContactSegments.ListParams = {}
        with pytest.raises(ValueError) as exc_info:
            await i10.Contacts.Segments.list_async(params)
        assert "Either contact_id or email must be provided" in str(exc_info.value)

    async def test_should_list_contact_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.ListParams = {
            "contact_id": "contact-123",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Contacts.Segments.list_async(params)
