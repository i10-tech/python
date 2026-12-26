from unittest import TestCase
from unittest.mock import create_autospec

import i10
from i10 import HTTPClient
from tests.conftest import I10BaseTest

# flake8: noqa


class TestI10Automations(I10BaseTest):
    def test_automations_create(self) -> None:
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
                {
                    "key": "email_1",
                    "type": "send_email",
                    "config": {"template": {"id": "tpl_123"}},
                },
            ],
            "connections": [
                {"from": "trigger_1", "to": "email_1"},
            ],
        }
        automation = i10.Automations.create(params)
        assert automation["object"] == "automation"
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    def test_automations_create_with_status(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Automations.CreateParams = {
            "name": "Welcome Sequence",
            "status": "enabled",
            "steps": [
                {
                    "key": "trigger_1",
                    "type": "trigger",
                    "config": {"event_name": "user.signed_up"},
                },
            ],
            "connections": [],
        }
        automation = i10.Automations.create(params)
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    def test_automations_get(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Welcome Sequence",
                "status": "enabled",
                "created_at": "2024-01-01 00:00:00+00",
                "updated_at": "2024-01-02 00:00:00+00",
                "steps": [
                    {
                        "key": "trigger_1",
                        "type": "trigger",
                        "config": {"event_name": "user.signed_up"},
                    }
                ],
                "connections": [],
            }
        )

        automation = i10.Automations.get("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert automation["object"] == "automation"
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert automation["name"] == "Welcome Sequence"
        assert automation["status"] == "enabled"
        assert automation["created_at"] == "2024-01-01 00:00:00+00"
        assert automation["updated_at"] == "2024-01-02 00:00:00+00"
        assert len(automation["steps"]) == 1
        assert automation["steps"][0]["key"] == "trigger_1"
        assert automation["steps"][0]["type"] == "trigger"
        assert len(automation["connections"]) == 0

    def test_automations_update(self) -> None:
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
        automation = i10.Automations.update(params)
        assert automation["object"] == "automation"
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    def test_automations_update_name(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        params: i10.Automations.UpdateParams = {
            "automation_id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            "name": "Updated Sequence",
        }
        automation = i10.Automations.update(params)
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    def test_automations_remove(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "deleted": True,
            }
        )

        resp = i10.Automations.remove("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert resp["object"] == "automation"
        assert resp["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert resp["deleted"] is True

    def test_automations_duplicate(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "e169aa45-1ecf-4183-9955-b1499d5701d3",
            }
        )

        resp = i10.Automations.duplicate("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert resp["object"] == "automation"
        assert resp["id"] == "e169aa45-1ecf-4183-9955-b1499d5701d3"

    def test_automations_stop(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "status": "disabled",
            }
        )

        resp = i10.Automations.stop("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert resp["object"] == "automation"
        assert resp["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert resp["status"] == "disabled"

    def test_automations_list(self) -> None:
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
                    {
                        "id": "c7e35c9f-bf1c-5d4d-cf1d-460cce08492f",
                        "name": "Onboarding Flow",
                        "status": "disabled",
                        "created_at": "2024-02-01 00:00:00+00",
                        "updated_at": "2024-02-02 00:00:00+00",
                    },
                ],
            }
        )

        automations = i10.Automations.list()
        assert automations["object"] == "list"
        assert automations["has_more"] is False
        assert len(automations["data"]) == 2

        first = automations["data"][0]
        assert first["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"
        assert first["name"] == "Welcome Sequence"
        assert first["status"] == "enabled"
        assert first["created_at"] == "2024-01-01 00:00:00+00"

        second = automations["data"][1]
        assert second["id"] == "c7e35c9f-bf1c-5d4d-cf1d-460cce08492f"
        assert second["status"] == "disabled"

    def test_automations_list_with_status_filter(self) -> None:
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

        params: i10.Automations.ListParams = {"status": "enabled"}
        automations = i10.Automations.list(params=params)
        assert automations["object"] == "list"
        assert len(automations["data"]) == 1
        assert automations["data"][0]["status"] == "enabled"

    def test_automations_list_with_pagination_params(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": True,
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

        params: i10.Automations.ListParams = {
            "limit": 10,
            "after": "some-cursor",
        }
        automations = i10.Automations.list(params=params)
        assert automations["has_more"] is True
        assert len(automations["data"]) == 1

    def test_automations_list_runs(self) -> None:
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
                    {
                        "id": "run_456",
                        "status": "running",
                        "started_at": "2024-01-02 10:00:00+00",
                        "completed_at": None,
                        "created_at": "2024-01-02 09:59:00+00",
                    },
                ],
            }
        )

        runs = i10.Automations.Runs.list("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        assert runs["object"] == "list"
        assert runs["has_more"] is False
        assert len(runs["data"]) == 2

        first = runs["data"][0]
        assert first["id"] == "run_123"
        assert first["status"] == "completed"
        assert first["started_at"] == "2024-01-01 10:00:00+00"
        assert first["completed_at"] == "2024-01-01 10:05:00+00"

        second = runs["data"][1]
        assert second["id"] == "run_456"
        assert second["status"] == "running"
        assert second["completed_at"] is None

    def test_automations_list_runs_with_status_filter(self) -> None:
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

        params: i10.Automations.Runs.ListParams = {"status": "completed"}
        runs = i10.Automations.Runs.list(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", params=params
        )
        assert len(runs["data"]) == 1
        assert runs["data"][0]["status"] == "completed"

    def test_automations_get_run(self) -> None:
        self.set_mock_json(
            {
                "object": "automation_run",
                "id": "run_123",
                "status": "completed",
                "started_at": "2024-01-01 10:00:00+00",
                "completed_at": "2024-01-01 10:05:00+00",
                "created_at": "2024-01-01 09:59:00+00",
                "steps": [
                    {
                        "key": "trigger_1",
                        "type": "trigger",
                        "status": "completed",
                        "started_at": "2024-01-01 10:00:00+00",
                        "completed_at": "2024-01-01 10:00:01+00",
                        "output": None,
                        "error": None,
                        "created_at": "2024-01-01 09:59:00+00",
                    },
                    {
                        "key": "email_1",
                        "type": "send_email",
                        "status": "completed",
                        "started_at": "2024-01-01 10:01:00+00",
                        "completed_at": "2024-01-01 10:01:02+00",
                        "output": None,
                        "error": None,
                        "created_at": "2024-01-01 09:59:00+00",
                    },
                ],
            }
        )

        run = i10.Automations.Runs.get(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", "run_123"
        )
        assert run["object"] == "automation_run"
        assert run["id"] == "run_123"
        assert run["status"] == "completed"
        assert run["started_at"] == "2024-01-01 10:00:00+00"
        assert run["completed_at"] == "2024-01-01 10:05:00+00"
        assert len(run["steps"]) == 2
        assert run["steps"][0]["key"] == "trigger_1"
        assert run["steps"][0]["type"] == "trigger"
        assert run["steps"][0]["status"] == "completed"
        assert run["steps"][1]["key"] == "email_1"
        assert run["steps"][1]["type"] == "send_email"

    def test_automations_create_with_skip_repeats_step(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
            }
        )

        skip_config: i10.SkipRepeatsStepConfig = {
            "skip": "for",
            "duration": "30 days",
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
                    "key": "once",
                    "type": "skip_repeats",
                    "config": dict(skip_config),
                },
                {
                    "key": "welcome",
                    "type": "send_email",
                    "config": {"template": {"id": "tmpl_123"}},
                },
            ],
            "connections": [
                {"from": "trigger", "to": "once"},
                {"from": "once", "to": "welcome"},
            ],
        }
        automation = i10.Automations.create(params)
        assert automation["id"] == "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"

    def test_automations_get_with_skip_repeats_step(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Welcome",
                "status": "enabled",
                "created_at": "2024-01-01 00:00:00+00",
                "updated_at": "2024-01-02 00:00:00+00",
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
        )

        automation = i10.Automations.get("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        step = automation["steps"][1]
        assert step["type"] == "skip_repeats"
        config: i10.SkipRepeatsStepConfig = step["config"]
        assert config == {"skip": "always"}

    def test_automations_get_run_skipped_by_skip_repeats(self) -> None:
        self.set_mock_json(
            {
                "object": "automation_run",
                "id": "run_456",
                "status": "skipped",
                "status_reason": "skip_repeats",
                "started_at": "2024-01-02 10:00:00+00",
                "completed_at": "2024-01-02 10:00:01+00",
                "created_at": "2024-01-02 09:59:00+00",
                "steps": [
                    {
                        "key": "once",
                        "type": "skip_repeats",
                        "status": "skipped",
                        "started_at": "2024-01-02 10:00:00+00",
                        "completed_at": "2024-01-02 10:00:01+00",
                        "output": {
                            "skipped": True,
                            "reason": "skip_repeats",
                            "blocking_run_id": "run_123",
                            "contact_id": "contact_789",
                        },
                        "error": None,
                        "created_at": "2024-01-02 09:59:00+00",
                    },
                ],
            }
        )

        run = i10.Automations.Runs.get(
            "b6d24b8e-af0b-4c3c-be0c-359bbd97381e", "run_456"
        )
        assert run["status"] == "skipped"
        reason: i10.AutomationRunSkipReason = "skip_repeats"
        assert run.get("status_reason") == reason
        step = run["steps"][0]
        assert step["type"] == "skip_repeats"
        assert step["status"] == "skipped"
        output: i10.SkipRepeatsStepOutput = step["output"]
        assert output["skipped"] is True
        assert output["reason"] == "skip_repeats"
        assert output["blocking_run_id"] == "run_123"
        assert output.get("contact_id") == "contact_789"

    def test_automations_create_with_topic_update_step(self) -> None:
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

        # Request.make_request is patched by the base class, so stop it and
        # assert the JSON the HTTP client actually receives.
        self.patcher.stop()
        mock_client = create_autospec(HTTPClient, instance=True)
        mock_client.request.return_value = (
            b'{"object": "automation", "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"}',
            200,
            {"Content-Type": "application/json"},
        )
        previous_client = i10.default_http_client
        i10.default_http_client = mock_client
        try:
            automation = i10.Automations.create(params)
        finally:
            i10.default_http_client = previous_client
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

    def test_automations_get_with_topic_update_step(self) -> None:
        self.set_mock_json(
            {
                "object": "automation",
                "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e",
                "name": "Welcome",
                "status": "enabled",
                "created_at": "2024-01-01 00:00:00+00",
                "updated_at": "2024-01-02 00:00:00+00",
                "steps": [
                    {
                        "key": "trigger",
                        "type": "trigger",
                        "config": {"event_name": "user.created"},
                    },
                    {
                        "key": "opt_out",
                        "type": "topic_update",
                        "config": {
                            "topic_id": "topic_123",
                            "subscription": "opt_out",
                        },
                    },
                ],
                "connections": [{"from": "trigger", "to": "opt_out"}],
            }
        )

        automation = i10.Automations.get("b6d24b8e-af0b-4c3c-be0c-359bbd97381e")
        step = automation["steps"][1]
        assert step["key"] == "opt_out"
        assert step["type"] == "topic_update"
        config: i10.TopicUpdateStepConfig = step["config"]
        assert config == {"topic_id": "topic_123", "subscription": "opt_out"}


class TestI10AutomationsCreateRequest(TestCase):
    def setUp(self) -> None:
        i10.api_key = "i10_live_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.name = "mock"
        self.mock_client.request.return_value = (
            b'{"object": "automation", "id": "b6d24b8e-af0b-4c3c-be0c-359bbd97381e"}',
            201,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = i10.default_http_client
        i10.default_http_client = self.mock_client

    def tearDown(self) -> None:
        i10.default_http_client = self.previous_http_client

    def test_automations_create_sends_the_skip_repeats_step(self) -> None:
        skip_config: i10.SkipRepeatsStepConfig = {
            "skip": "for",
            "duration": "30 days",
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
                    "key": "once",
                    "type": "skip_repeats",
                    "config": dict(skip_config),
                },
            ],
            "connections": [{"from": "trigger", "to": "once"}],
        }
        i10.Automations.create(params)

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/automations"
        assert kwargs["json"]["steps"][1] == {
            "key": "once",
            "type": "skip_repeats",
            "config": {"skip": "for", "duration": "30 days"},
        }

    def test_automations_stop_with_drain(self) -> None:
        self.mock_client.request.return_value = (
            b'{"object": "automation", "id": "auto_123", "status": "draining"}',
            200,
            {"Content-Type": "application/json"},
        )
        resp = i10.Automations.stop("auto_123", {"drain": True})
        assert resp["status"] == "draining"
        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/automations/auto_123/stop"
        assert kwargs["json"] == {"drain": True}

    def test_automations_runs_cancel(self) -> None:
        self.mock_client.request.return_value = (
            b'{"object": "automation_run", "id": "run_123", "status": "cancelled"}',
            200,
            {"Content-Type": "application/json"},
        )
        resp = i10.Automations.Runs.cancel("auto_123", "run_123")
        assert resp["object"] == "automation_run"
        assert resp["id"] == "run_123"
        assert resp["status"] == "cancelled"
        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert (
            kwargs["url"] == f"{i10.api_url}/automations/auto_123/runs/run_123/cancel"
        )

    def test_automations_runs_retry(self) -> None:
        self.mock_client.request.return_value = (
            b'{"object": "automation_run", "id": "run_456"}',
            200,
            {"Content-Type": "application/json"},
        )
        resp = i10.Automations.Runs.retry("auto_123", "run_123")
        assert resp["object"] == "automation_run"
        assert resp["id"] == "run_456"
        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/automations/auto_123/runs/run_123/retry"
