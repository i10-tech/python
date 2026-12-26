import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest
from tests.domain_forge_test import forge_domain_json

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestDomainForgeAsync(AsyncI10BaseTest):
    async def test_domain_forge_enable_async(self) -> None:
        self.set_mock_json(forge_domain_json())

        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
            "custom_return_path": "send",
        }
        domain = await i10.Domains.Forge.enable_async(params)
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["name"] == "example.com"
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/domains/d91cd9bd-1176-453e-8fc1-35364d380206/forge"
        )

    async def test_domain_forge_enable_async_without_custom_return_path(self) -> None:
        self.set_mock_json(forge_domain_json())

        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        }
        domain = await i10.Domains.Forge.enable_async(params)
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["status"] == "pending"

    async def test_should_enable_forge_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Domains.Forge.enable_async(params)
