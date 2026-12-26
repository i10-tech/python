from unittest.mock import AsyncMock

import pytest

import i10
from i10.exceptions import NoContentError
from tests.conftest import AsyncI10BaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10AutomationsAsync(AsyncI10BaseTest):
    async def test_automations_create_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Automations.CreateParams = {
            "name": "Welcome Sequence",
            "steps": [
                {
                    "key": "trigger_1",
                    "type": "trigger",
                    "config": {"event_name": "user.signed_up"},
                },
            ],
            "connections": [],
        }
        automation = await i10.Automations.create_async(params)
        assert automation["object"] == "automation"
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_automations_create_async_with_skip_repeats_step(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Automations.CreateParams = {
            "name": "Welcome",
            "steps": [
                {
                    "key": "trigger",
                    "type": "trigger",
                    "config": {"event_name": "user.created"},
                },
                {
                    "key": "once",
                    "type": "skip_repeats",
                    "config": {"skip": "always"},
                },
            ],
            "connections": [{"from": "trigger", "to": "once"}],
        }
        automation = await i10.Automations.create_async(params)
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_automations_create_async_with_topic_update_step(self) -> None:
        topic_config: i10.TopicUpdateStepConfig = {
            "topic_id": "topic_123",
            "subscription": "opt_out",
        }
        params: i10.Automations.CreateParams = {
            "name": "Welcome",
            "steps": [
                {
                    "key": "trigger",
                    "type": "trigger",
                    "config": {"event_name": "user.created"},
                },
                {
                    "key": "opt_out",
                    "type": "topic_update",
                    "config": dict(topic_config),
                },
            ],
            "connections": [{"from": "trigger", "to": "opt_out"}],
        }

        # AsyncRequest.make_request is patched by the base class, so stop it
        # and assert the JSON the async HTTP client actually receives.
        self.patcher.stop()
        mock_client = AsyncMock()
        mock_client.request.return_value = (
            b'{"object": "automation", "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"}',
            200,
            {"content-type": "application/json"},
        )
        previous_client = i10.default_async_http_client
        i10.default_async_http_client = mock_client
        try:
            automation = await i10.Automations.create_async(params)
        finally:
            i10.default_async_http_client = previous_client
            self.patcher.start()

        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        _, kwargs = mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/automations"
        sent_step = kwargs["json"]["steps"][1]
        assert sent_step["key"] == "opt_out"
        assert sent_step["type"] == "topic_update"
        sent_config: i10.TopicUpdateStepConfig = sent_step["config"]
        assert sent_config == {
            "topic_id": "topic_123",
            "subscription": "opt_out",
        }

    async def test_automations_create_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        params: i10.Automations.CreateParams = {
            "name": "Welcome Sequence",
            "steps": [
                {
                    "key": "trigger_1",
                    "type": "trigger",
                    "config": {"event_name": "user.signed_up"},
                },
            ],
            "connections": [],
        }
        with pytest.raises(NoContentError):
            _ = await i10.Automations.create_async(params)

    async def test_automations_get_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Welcome Sequence",
                "status": "enabled",
                "created_at": "2024-01-01 00:00:00+00",
                "updated_at": "2024-01-02 00:00:00+00",
                "steps": [],
                "connections": [],
            }
        )

        automation = await i10.Automations.get_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        )
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert automation["name"] == "Welcome Sequence"
        assert automation["status"] == "enabled"

    async def test_automations_get_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.get_async("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")

    async def test_automations_update_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Automations.UpdateParams = {
            "automation_id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            "status": "enabled",
        }
        automation = await i10.Automations.update_async(params)
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_automations_update_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        params: i10.Automations.UpdateParams = {
            "automation_id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            "status": "enabled",
        }
        with pytest.raises(NoContentError):
            _ = await i10.Automations.update_async(params)

    async def test_automations_remove_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "deleted": True,
            }
        )

        resp = await i10.Automations.remove_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        )
        assert resp["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert resp["deleted"] is True

    async def test_automations_remove_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.remove_async(
                "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
            )

    async def test_automations_duplicate_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "e169aa45-1ecf-4183-9955-b1499d5701d3",
            }
        )

        resp = await i10.Automations.duplicate_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        )
        assert resp["object"] == "automation"
        assert resp["id"] == "e169aa45-1ecf-4183-9955-b1499d5701d3"

    async def test_automations_duplicate_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.duplicate_async(
                "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
            )

    async def test_automations_stop_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "status": "disabled",
            }
        )

        resp = await i10.Automations.stop_async("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert resp["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert resp["status"] == "disabled"

    async def test_automations_stop_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.stop_async("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")

    async def test_automations_list_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                        "name": "Welcome Sequence",
                        "status": "enabled",
                        "created_at": "2024-01-01 00:00:00+00",
                        "updated_at": "2024-01-02 00:00:00+00",
                    },
                ],
            }
        )

        automations = await i10.Automations.list_async()
        assert automations["object"] == "list"
        assert automations["has_more"] is False
        assert len(automations["data"]) == 1
        assert automations["data"][0]["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    async def test_automations_list_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.list_async()

    async def test_automations_list_runs_async(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "run_123",
                        "status": "completed",
                        "started_at": "2024-01-01 10:00:00+00",
                        "completed_at": "2024-01-01 10:05:00+00",
                        "created_at": "2024-01-01 09:59:00+00",
                    },
                ],
            }
        )

        runs = await i10.Automations.Runs.list_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        )
        assert runs["object"] == "list"
        assert len(runs["data"]) == 1
        assert runs["data"][0]["id"] == "run_123"
        assert runs["data"][0]["status"] == "completed"

    async def test_automations_list_runs_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.Runs.list_async(
                "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
            )

    async def test_automations_get_run_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation_run",
                "id": "run_123",
                "status": "completed",
                "started_at": "2024-01-01 10:00:00+00",
                "completed_at": "2024-01-01 10:05:00+00",
                "created_at": "2024-01-01 09:59:00+00",
                "steps": [],
            }
        )

        run = await i10.Automations.Runs.get_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", "run_123"
        )
        assert run["object"] == "automation_run"
        assert run["id"] == "run_123"
        assert run["status"] == "completed"

    async def test_automations_get_run_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.Runs.get_async(
                "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", "run_123"
            )

    async def test_automations_stop_async_with_drain(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "status": "draining",
            }
        )
        resp = await i10.Automations.stop_async(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", {"drain": True}
        )
        assert resp["status"] == "draining"
        self.mock.assert_awaited_once_with(
            url="https://api.i10.tech/automations/b6d24b8e-af0b-4c3c-be0c-359bbd97381e/stop"
        )

    async def test_automations_runs_cancel_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation_run",
                "id": "run_123",
                "status": "cancelled",
            }
        )
        resp = await i10.Automations.Runs.cancel_async("auto_123", "run_123")
        assert resp["object"] == "automation_run"
        assert resp["id"] == "run_123"
        assert resp["status"] == "cancelled"
        self.mock.assert_awaited_once_with(
            url="https://api.i10.tech/automations/auto_123/runs/run_123/cancel"
        )

    async def test_automations_runs_cancel_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.Runs.cancel_async("auto_123", "run_123")

    async def test_automations_runs_retry_async(self) -> None:
        self.set_mock_json(
            {
                "object": "automation_run",
                "id": "run_456",
            }
        )
        resp = await i10.Automations.Runs.retry_async("auto_123", "run_123")
        assert resp["object"] == "automation_run"
        assert resp["id"] == "run_456"
        self.mock.assert_awaited_once_with(
            url="https://api.i10.tech/automations/auto_123/runs/run_123/retry"
        )

    async def test_automations_runs_retry_async_raises_when_no_content(self) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.Automations.Runs.retry_async("auto_123", "run_123")
