import pytest

import i10
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestDotSegmentPathAsync(AsyncI10BaseTest):
    async def test_dot_segment_ids_are_rejected_before_sending_async(self) -> None:
        with pytest.raises(ValueError, match="cannot be `.` or `..`"):
            await i10.Domains.remove_async("../api-keys/key_id")
        self.mock.assert_not_called()
