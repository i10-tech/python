import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10ApiKeysAsync(AsyncI10BaseTest):
    async def test_api_keys_create_async(self) -> None:
        self.set_mock_json(
            {
                "id": "dacf4072-4119-4d88-932f-6202748ac7c8",
                "token": "i10_live_mock_token",
            }
        )

        params: i10.ApiKeys.CreateParams = {
            "name": "prod",
        }
        key = await i10.ApiKeys.create_async(params)
        assert key["id"] == "dacf4072-4119-4d88-932f-6202748ac7c8"

    async def test_should_create_api_key_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ApiKeys.CreateParams = {
            "name": "prod",
        }
        with pytest.raises(NoContentError):
            _ = await i10.ApiKeys.create_async(params)

    async def test_api_keys_list_async(self) -> None:
        self.set_mock_json(
            {
                "data": [
                    {
                        "id": "91f3200a-df72-4654-b0cd-f202395f5354",
                        "name": "Production",
                        "created_at": "2023-04-08 00:11:13.110779+00",
                    }
                ]
            }
        )

        keys: i10.ApiKeys.ListResponse = await i10.ApiKeys.list_async()
        for key in keys["data"]:
            assert key["id"] == "91f3200a-df72-4654-b0cd-f202395f5354"
            assert key["name"] == "Production"
            assert key["created_at"] == "2023-04-08 00:11:13.110779+00"

    async def test_should_list_api_key_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.ApiKeys.list_async()

    async def test_api_keys_update_async(self) -> None:
        self.set_mock_json(
            {
                "object": "api_key",
                "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
            }
        )

        params: i10.ApiKeys.UpdateParams = {
            "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
            "name": "updated-name",
        }
        updated_key: i10.ApiKeys.UpdateApiKeyResponse = await i10.ApiKeys.update_async(
            params
        )
        assert updated_key["object"] == "api_key"
        assert updated_key["id"] == "4ef9a417-02e9-4d39-ad75-9611e0fcc33c"

    async def test_should_update_api_key_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.ApiKeys.UpdateParams = {
            "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
            "name": "updated-name",
        }
        with pytest.raises(NoContentError):
            _ = await i10.ApiKeys.update_async(params)

    async def test_api_keys_remove_async(self) -> None:
        self.set_mock_json(
            {
                "object": "api_key",
                "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
                "deleted": True,
            }
        )

        deleted_key: i10.ApiKeys.DeleteApiKeyResponse = await i10.ApiKeys.remove_async(
            api_key_id="4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
        )
        assert deleted_key["object"] == "api_key"
        assert deleted_key["id"] == "4ef9a417-02e9-4d39-ad75-9611e0fcc33c"
        assert deleted_key["deleted"] is True
