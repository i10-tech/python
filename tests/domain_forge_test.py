from typing import Any, Dict
from unittest import TestCase
from unittest.mock import create_autospec

import i10
from i10.exceptions import NoContentError
from i10.http_client import HTTPClient
from tests.conftest import I10BaseTest

# flake8: noqa


def forge_domain_json() -> Dict[str, Any]:
    return {
        "object": "domain",
        "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        "name": "example.com",
        "status": "pending",
        "created_at": "2026-11-11 10:00:00.000000+00",
        "region": "us-east-1",
        "records": [
            {
                "record": "SPF",
                "name": "send",
                "value": "v=spf1 include:spf.example.com ~all",
                "type": "TXT",
                "ttl": "Auto",
                "status": "pending",
            },
            {
                "record": "DKIM",
                "name": "i10._domainkey",
                "value": "i10._domainkey.example.com.dkim.example.com.",
                "type": "CNAME",
                "ttl": "Auto",
                "status": "pending",
            },
        ],
        "open_tracking": False,
        "click_tracking": False,
    }


class TestDomainForge(I10BaseTest):
    def test_domain_forge_enable(self) -> None:
        self.set_mock_json(forge_domain_json())

        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
            "custom_return_path": "send",
        }
        domain: i10.Domain = i10.Domains.Forge.enable(params)
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["name"] == "example.com"
        assert domain["status"] == "pending"
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/domains/d91cd9bd-1176-453e-8fc1-35364d380206/forge"
        )

    def test_domain_forge_enable_without_custom_return_path(self) -> None:
        self.set_mock_json(forge_domain_json())

        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        }
        domain = i10.Domains.Forge.enable(params)
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["status"] == "pending"

    def test_should_enable_forge_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        }
        with self.assertRaises(NoContentError):
            _ = i10.Domains.Forge.enable(params)


class TestDomainForgeRequestBody(TestCase):
    def setUp(self) -> None:
        i10.api_key = "i10_live_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.request.return_value = (
            b'{"id": "d91cd9bd-1176-453e-8fc1-35364d380206"}',
            200,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = i10.default_http_client
        i10.default_http_client = self.mock_client

    def tearDown(self) -> None:
        i10.default_http_client = self.previous_http_client

    def test_enable_sends_custom_return_path_and_no_id(self) -> None:
        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
            "custom_return_path": "send",
        }
        i10.Domains.Forge.enable(params)

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["json"] == {"custom_return_path": "send"}

    def test_enable_sends_empty_body_without_custom_return_path(self) -> None:
        params: i10.Domains.Forge.EnableParams = {
            "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
        }
        i10.Domains.Forge.enable(params)

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["json"] == {}
