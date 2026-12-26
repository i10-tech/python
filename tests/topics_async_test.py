from unittest.mock import AsyncMock

import pytest
from typing_extensions import assert_type

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10TopicsAsync(AsyncI10BaseTest):
    async def test_topics_create_async(self) -> None:
        self.set_mock_json(
            {
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Topics.CreateParams = {
            "name": "Weekly Newsletter",
            "default_subscription": "opt_in",
        }
        topic = await i10.Topics.create_async(params)
        assert topic["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_should_create_topics_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Topics.CreateParams = {
            "name": "Weekly Newsletter",
            "default_subscription": "opt_in",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Topics.create_async(params)

    async def test_topics_get_async(self) -> None:
        self.set_mock_json(
            {
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Weekly Newsletter",
                "description": "Weekly newsletter for our subscribers",
                "default_subscription": "opt_in",
                "created_at": "2023-04-08 00:11:13.110779+00",
            }
        )

        topic = await i10.Topics.get_async(id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert topic["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert topic["name"] == "Weekly Newsletter"

    async def test_should_get_topics_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Topics.get_async(id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e")

    async def test_topics_update_async(self) -> None:
        self.set_mock_json(
            {
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Topics.UpdateParams = {
            "name": "Monthly Newsletter",
            "description": "Monthly newsletter for our subscribers",
        }
        topic = await i10.Topics.update_async(
            id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e", params=params
        )
        assert topic["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_should_update_topics_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        params: i10.Topics.UpdateParams = {
            "name": "Monthly Newsletter",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Topics.update_async(
                id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e", params=params
            )

    async def test_topics_remove_async(self) -> None:
        self.set_mock_json(
            {
                "object": "topic",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "deleted": True,
            }
        )

        removed = await i10.Topics.remove_async("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert removed["object"] == "topic"
        assert removed["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert removed["deleted"] is True

    async def test_should_remove_topics_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Topics.remove_async(id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e")

    async def test_topics_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                        "name": "Weekly Newsletter",
                        "description": "Weekly newsletter for our subscribers",
                        "default_subscription": "opt_in",
                        "created_at": "2023-04-08 00:11:13.110779+00",
                    }
                ],
            }
        )

        topics: i10.Topics.ListResponse = await i10.Topics.list_async()
        assert topics["object"] == "list"
        assert topics["has_more"] is False
        assert topics["data"][0]["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_should_list_topics_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Topics.list_async()

    async def test_topics_get_async_returns_visibility(self) -> None:
        self.set_mock_json(
            {
                "object": "topic",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Weekly Newsletter",
                "description": "Weekly newsletter for our subscribers",
                "default_subscription": "opt_in",
                "visibility": "public",
                "created_at": "2026-04-08 00:11:13.110779+00",
            }
        )

        topic = await i10.Topics.get_async(id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert_type(topic["visibility"], i10.TopicVisibility)
        assert topic["visibility"] == "public"

    async def test_topics_list_async_returns_visibility(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                        "name": "Weekly Newsletter",
                        "description": "Weekly newsletter for our subscribers",
                        "default_subscription": "opt_in",
                        "visibility": "public",
                        "created_at": "2026-04-08 00:11:13.110779+00",
                    }
                ],
            }
        )

        topics = await i10.Topics.list_async()
        assert_type(topics["data"][0]["visibility"], i10.TopicVisibility)
        assert topics["data"][0]["visibility"] == "public"


class TestTopicsRequestBodyAsync:
    def setup_method(self) -> None:
        self.previous_api_key = i10.api_key
        i10.api_key = "i10_live_123"
        self.mock_client = AsyncMock()
        self.mock_client.request.return_value = (
            b'{"object": "topic", "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"}',
            200,
            {"content-type": "application/json"},
        )
        self.previous_async_http_client = i10.default_async_http_client
        i10.default_async_http_client = self.mock_client

    def teardown_method(self) -> None:
        i10.default_async_http_client = self.previous_async_http_client
        i10.api_key = self.previous_api_key

    async def test_create_async_sends_visibility(self) -> None:
        params: i10.Topics.CreateParams = {
            "name": "Weekly Newsletter",
            "default_subscription": "opt_in",
            "visibility": "public",
        }
        await i10.Topics.create_async(params)

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/topics"
        assert kwargs["json"] == {
            "name": "Weekly Newsletter",
            "default_subscription": "opt_in",
            "visibility": "public",
        }

    async def test_update_async_sends_visibility(self) -> None:
        params: i10.Topics.UpdateParams = {"visibility": "private"}
        await i10.Topics.update_async(
            id="b6d24b8e-af0b-4c3c-be0c-359bbd97381e", params=params
        )

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "patch"
        assert (
            kwargs["url"]
            == f"{i10.api_url}/topics/b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        )
        assert kwargs["json"] == {"visibility": "private"}
