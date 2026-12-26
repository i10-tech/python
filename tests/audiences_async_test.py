import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10SegmentsAsync(AsyncI10BaseTest):
    async def test_segments_create_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "name": "Registered Users",
            }
        )

        params: i10.Segments.CreateParams = {
            "name": "Python SDK Segment",
        }
        segment = await i10.Segments.create_async(params)
        assert segment["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert segment["name"] == "Registered Users"

    async def test_should_create_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Segments.CreateParams = {
            "name": "Python SDK Segment",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Segments.create_async(params)

    async def test_segments_get_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "name": "Registered Users",
                "created_at": "2023-10-06 22:59:55.977+00",
            }
        )

        segment = await i10.Segments.get_async(
            id="78261eea-8f8b-4381-83c6-79fa7120f1cf"
        )
        assert segment["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert segment["name"] == "Registered Users"
        assert segment["created_at"] == "2023-10-06 22:59:55.977+00"

    async def test_should_get_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Segments.get_async(id="78261eea-8f8b-4381-83c6-79fa7120f1cf")

    async def test_segments_remove_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "deleted": True,
            }
        )

        rmed = await i10.Segments.remove_async("78261eea-8f8b-4381-83c6-79fa7120f1cf")
        assert rmed["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert rmed["deleted"] is True

    async def test_should_remove_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Segments.remove_async(
                id="78261eea-8f8b-4381-83c6-79fa7120f1cf"
            )

    async def test_segments_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "data": [
                    {
                        "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                        "name": "Registered Users",
                        "created_at": "2023-10-06 22:59:55.977+00",
                    }
                ],
            }
        )

        segments: i10.Segments.ListResponse = await i10.Segments.list_async()
        assert segments["data"][0]["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert segments["data"][0]["name"] == "Registered Users"

    async def test_should_list_segments_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Segments.list_async()


class TestI10AudiencesAsync(AsyncI10BaseTest):
    async def test_audiences_create_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "name": "Registered Users",
            }
        )

        params: i10.Audiences.CreateParams = {
            "name": "Python SDK Audience",
        }
        with pytest.warns(DeprecationWarning):
            audience = await i10.Audiences.create_async(params)
        assert audience["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert audience["name"] == "Registered Users"

    async def test_audiences_create_async_raises_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Audiences.CreateParams = {
            "name": "Python SDK Audience",
        }
        with pytest.warns(DeprecationWarning):
            with pytest.raises(NoContentError):
                _ = await i10.Audiences.create_async(params)

    async def test_audiences_get_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "name": "Registered Users",
                "created_at": "2023-10-06 22:59:55.977+00",
            }
        )

        with pytest.warns(DeprecationWarning):
            audience = await i10.Audiences.get_async(
                id="78261eea-8f8b-4381-83c6-79fa7120f1cf"
            )
        assert audience["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert audience["name"] == "Registered Users"
        assert audience["created_at"] == "2023-10-06 22:59:55.977+00"

    async def test_audiences_get_async_raises_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.warns(DeprecationWarning):
            with pytest.raises(NoContentError):
                _ = await i10.Audiences.get_async(
                    id="78261eea-8f8b-4381-83c6-79fa7120f1cf"
                )

    async def test_audiences_remove_async(self) -> None:
        self.set_mock_json(
            {
                "object": "audience",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                "deleted": True,
            }
        )

        with pytest.warns(DeprecationWarning):
            rmed: i10.Audiences.RemoveAudienceResponse = (
                await i10.Audiences.remove_async("78261eea-8f8b-4381-83c6-79fa7120f1cf")
            )
        assert rmed["object"] == "audience"
        assert rmed["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert rmed["deleted"] is True

    async def test_audiences_remove_async_raises_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.warns(DeprecationWarning):
            with pytest.raises(NoContentError):
                _ = await i10.Audiences.remove_async(
                    id="78261eea-8f8b-4381-83c6-79fa7120f1cf"
                )

    async def test_audiences_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
                        "name": "Registered Users",
                        "created_at": "2023-10-06 22:59:55.977+00",
                    }
                ],
            }
        )

        with pytest.warns(DeprecationWarning):
            audiences: i10.Audiences.ListResponse = await i10.Audiences.list_async()
        assert audiences["object"] == "list"
        assert audiences["has_more"] is False
        assert audiences["data"][0]["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"
        assert audiences["data"][0]["name"] == "Registered Users"

    async def test_audiences_list_async_raises_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.warns(DeprecationWarning):
            with pytest.raises(NoContentError):
                _ = await i10.Audiences.list_async()
