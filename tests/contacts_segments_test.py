import i10
from i10.exceptions import NoContentError
from tests.conftest import I10BaseTest

# flake8: noqa


class TestI10ContactSegments(I10BaseTest):
    def test_contact_segments_add(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-123"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        response = i10.Contacts.Segments.add(params)
        assert response["id"] == "contact-segment-id-123"

    def test_contact_segments_add_with_email(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "email": "test@example.com",
        }
        response = i10.Contacts.Segments.add(params)
        assert response["id"] == "contact-segment-id-456"

    def test_contact_segments_add_encodes_email_identifier(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456"})

        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "email": "team/a?b@example.com",
        }
        response = i10.Contacts.Segments.add(params)
        assert response["id"] == "contact-segment-id-456"
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments/segment-123"
        )

    def test_contact_segments_add_raises_without_identifier(self) -> None:
        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
        }
        with self.assertRaises(ValueError) as context:
            i10.Contacts.Segments.add(params)
        assert "Either contact_id or email must be provided" in str(context.exception)

    def test_contact_segments_remove(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-123", "deleted": True})

        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        response = i10.Contacts.Segments.remove(params)
        assert response["id"] == "contact-segment-id-123"
        assert response["deleted"] is True

    def test_contact_segments_remove_with_email(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456", "deleted": True})

        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "email": "test@example.com",
        }
        response = i10.Contacts.Segments.remove(params)
        assert response["id"] == "contact-segment-id-456"
        assert response["deleted"] is True

    def test_contact_segments_remove_encodes_email_identifier(self) -> None:
        self.set_mock_json({"id": "contact-segment-id-456", "deleted": True})

        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "email": "team/a?b@example.com",
        }
        response = i10.Contacts.Segments.remove(params)
        assert response["deleted"] is True
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments/segment-123"
        )

    def test_contact_segments_remove_raises_without_identifier(self) -> None:
        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
        }
        with self.assertRaises(ValueError) as context:
            i10.Contacts.Segments.remove(params)
        assert "Either contact_id or email must be provided" in str(context.exception)

    def test_contact_segments_list(self) -> None:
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
            i10.Contacts.Segments.list(params)
        )
        assert response["object"] == "list"
        assert response["has_more"] is False
        assert len(response["data"]) == 2
        assert response["data"][0]["id"] == "segment-1"
        assert response["data"][1]["id"] == "segment-2"

    def test_contact_segments_list_with_email(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "segment-3",
                        "name": "Segment 3",
                        "created_at": "2023-10-08 22:59:55.977+00",
                    }
                ],
            }
        )

        params: i10.ContactSegments.ListParams = {
            "email": "test@example.com",
        }
        response = i10.Contacts.Segments.list(params)
        assert response["object"] == "list"
        assert response["has_more"] is False
        assert len(response["data"]) == 1
        assert response["data"][0]["id"] == "segment-3"

    def test_contact_segments_list_encodes_email_identifier(self) -> None:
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
        response = i10.Contacts.Segments.list(params)
        assert response["has_more"] is False
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/contacts/team%2Fa%3Fb%40example.com/segments"
        )

    def test_contact_segments_list_with_pagination(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": True,
                "data": [
                    {
                        "id": "segment-4",
                        "name": "Segment 4",
                        "created_at": "2023-10-09 22:59:55.977+00",
                    }
                ],
            }
        )

        params: i10.ContactSegments.ListParams = {
            "contact_id": "contact-123",
        }
        pagination: i10.ContactSegments.ListContactSegmentsParams = {
            "limit": 10,
            "after": "segment-3",
        }
        response = i10.Contacts.Segments.list(params, pagination)
        assert response["object"] == "list"
        assert response["has_more"] is True
        assert len(response["data"]) == 1

    def test_contact_segments_list_raises_without_identifier(self) -> None:
        params: i10.ContactSegments.ListParams = {}
        with self.assertRaises(ValueError) as context:
            i10.Contacts.Segments.list(params)
        assert "Either contact_id or email must be provided" in str(context.exception)

    def test_should_add_contact_segments_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.AddParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        with self.assertRaises(NoContentError):
            _ = i10.Contacts.Segments.add(params)

    def test_should_remove_contact_segments_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.RemoveParams = {
            "segment_id": "segment-123",
            "contact_id": "contact-456",
        }
        with self.assertRaises(NoContentError):
            _ = i10.Contacts.Segments.remove(params)

    def test_should_list_contact_segments_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ContactSegments.ListParams = {
            "contact_id": "contact-123",
        }
        with self.assertRaises(NoContentError):
            _ = i10.Contacts.Segments.list(params)
