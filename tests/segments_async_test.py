import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10SegmentsAsync(AsyncI10BaseTest):
    async def test_segments_update_async(self) -> None:
        self.set_mock_json(
            {
                "object": "segment",
                "id": "78261eea-8f8b-4381-83c6-79fa7120f1cf",
            }
        )

        params: i10.Segments.UpdateParams = {
            "name": "Renamed Segment",
        }
        segment = await i10.Segments.update_async(
            id="78261eea-8f8b-4381-83c6-79fa7120f1cf", params=params
        )
        assert segment["object"] == "segment"
        assert segment["id"] == "78261eea-8f8b-4381-83c6-79fa7120f1cf"

    async def test_update_segments_async_raises_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Segments.UpdateParams = {
            "name": "Renamed Segment",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Segments.update_async(
                id="78261eea-8f8b-4381-83c6-79fa7120f1cf", params=params
            )
