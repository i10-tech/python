from unittest import TestCase
from unittest.mock import create_autospec

from typing_extensions import assert_type

import i10
from i10.exceptions import NoContentError
from i10.http_client import HTTPClient
from tests.conftest import I10BaseTest

# flake8: noqa


class TestI10Domains(I10BaseTest):
    def test_domains_create(self) -> None:
        self.set_mock_json(
            {
                "id": "4dd369bc-aa82-4ff3-97de-514ae3000ee0",
                "name": "example.com",
                "created_at": "2023-03-28 17:12:02.059593+00",
                "status": "not_started",
                "records": [
                    {
                        "record": "SPF",
                        "name": "bounces",
                        "type": "MX",
                        "ttl": "Auto",
                        "status": "not_started",
                        "value": "feedback-smtp.us-east-1.amazonses.com",
                        "priority": 10,
                    },
                    {
                        "record": "SPF",
                        "name": "bounces",
                        "value": '"v=spf1 include:amazonses.com ~all"',
                        "type": "TXT",
                        "ttl": "Auto",
                        "status": "not_started",
                    },
                    {
                        "record": "DKIM",
                        "name": "nhapbbryle57yxg3fbjytyodgbt2kyyg._domainkey",
                        "value": "nhapbbryle57yxg3fbjytyodgbt2kyyg.dkim.amazonses.com.",
                        "type": "CNAME",
                        "status": "not_started",
                        "ttl": "Auto",
                    },
                    {
                        "record": "DKIM",
                        "name": "xbakwbe5fcscrhzshpap6kbxesf6pfgn._domainkey",
                        "value": "xbakwbe5fcscrhzshpap6kbxesf6pfgn.dkim.amazonses.com.",
                        "type": "CNAME",
                        "status": "not_started",
                        "ttl": "Auto",
                    },
                    {
                        "record": "DKIM",
                        "name": "txrcreso3dqbvcve45tqyosxwaegvhgn._domainkey",
                        "value": "txrcreso3dqbvcve45tqyosxwaegvhgn.dkim.amazonses.com.",
                        "type": "CNAME",
                        "status": "not_started",
                        "ttl": "Auto",
                    },
                ],
                "region": "us-east-1",
            }
        )

        create_params: i10.Domains.CreateParams = {
            "name": "example.com",
            "region": "us-east-1",
            "custom_return_path": "send",
        }
        domain: i10.Domains.CreateDomainResponse = i10.Domains.create(
            params=create_params
        )
        assert domain["id"] == "4dd369bc-aa82-4ff3-97de-514ae3000ee0"
        assert domain["name"] == "example.com"
        assert domain["status"] == "not_started"
        assert domain["created_at"] == "2023-03-28 17:12:02.059593+00"
        assert domain["region"] == "us-east-1"

    def test_should_create_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        create_params: i10.Domains.CreateParams = {
            "name": "example.com",
        }
        with self.assertRaises(NoContentError):
            _ = i10.Domains.create(params=create_params)

    def test_domains_get(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
                "name": "example.com",
                "status": "not_started",
                "created_at": "2023-04-26 20:21:26.347412+00",
                "region": "us-east-1",
            }
        )

        domain = i10.Domains.get(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
        )
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["name"] == "example.com"
        assert domain["status"] == "not_started"
        assert domain["created_at"] == "2023-04-26 20:21:26.347412+00"
        assert domain["region"] == "us-east-1"

    def test_should_get_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Domains.get(
                domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
            )

    def test_domains_list(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
                        "name": "example.com",
                        "status": "not_started",
                        "created_at": "2023-04-26 20:21:26.347412+00",
                        "region": "us-east-1",
                    }
                ],
            }
        )

        domains = i10.Domains.list()
        assert domains["object"] == "list"
        assert domains["has_more"] is False
        assert domains["data"][0]["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domains["data"][0]["name"] == "example.com"
        assert domains["data"][0]["status"] == "not_started"
        assert domains["data"][0]["created_at"] == "2023-04-26 20:21:26.347412+00"
        assert domains["data"][0]["region"] == "us-east-1"

    def test_should_list_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Domains.list()

    def test_domains_remove(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
                "deleted": True,
            }
        )

        domain = i10.Domains.remove(
            domain_id="4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
        )
        assert domain["deleted"] is True
        assert_type(domain, i10.Domains.RemoveDomainResponse)
        assert domain["object"] == "domain"
        assert domain["id"] == "4ef9a417-02e9-4d39-ad75-9611e0fcc33c"

    def test_should_remove_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Domains.remove(
                domain_id="4ef9a417-02e9-4d39-ad75-9611e0fcc33c",
            )

    def test_domains_verify(self) -> None:
        self.set_mock_json(
            {"object": "domain", "id": "d91cd9bd-1176-453e-8fc1-35364d380206"}
        )

        domain = i10.Domains.verify(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
        )
        assert_type(domain, i10.Domains.VerifyDomainResponse)
        assert domain["object"] == "domain"
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"

    def test_should_verify_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Domains.verify(
                domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
            )

    def test_domains_verify_with_forge_scope(self) -> None:
        self.set_mock_json(
            {"object": "domain", "id": "d91cd9bd-1176-453e-8fc1-35364d380206"}
        )

        params: i10.Domains.VerifyParams = {"scope": ["forge"]}
        domain = i10.Domains.verify(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
            params=params,
        )
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/domains/d91cd9bd-1176-453e-8fc1-35364d380206/verify"
        )

    def test_domains_get_connect_link_when_supported(self) -> None:
        self.set_mock_json(
            {
                "object": "connect_link",
                "supported": True,
                "dns_provider": "cloudflare",
                "links": [
                    {"purpose": "mail", "url": "https://dash.cloudflare.com/mail"},
                    {
                        "purpose": "tracking",
                        "url": "https://dash.cloudflare.com/tracking",
                    },
                ],
            }
        )

        link = i10.Domains.get_connect_link(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
        )
        assert_type(link, i10.Domains.GetConnectLinkResponse)
        assert link["supported"] is True
        assert link["dns_provider"] == "cloudflare"
        assert link["links"] == [
            {"purpose": "mail", "url": "https://dash.cloudflare.com/mail"},
            {"purpose": "tracking", "url": "https://dash.cloudflare.com/tracking"},
        ]
        assert (
            self.mock.call_args.kwargs["url"]
            == "https://api.i10.tech/domains/d91cd9bd-1176-453e-8fc1-35364d380206/connect-link"
        )

    def test_domains_get_connect_link_when_not_supported(self) -> None:
        self.set_mock_json({"object": "connect_link", "supported": False})

        link = i10.Domains.get_connect_link(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
        )
        assert link == {"object": "connect_link", "supported": False}

    def test_should_get_connect_link_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        with self.assertRaises(NoContentError):
            _ = i10.Domains.get_connect_link(
                domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
            )

    def test_domains_create_with_tracking_subdomain(self) -> None:
        self.set_mock_json(
            {
                "id": "4dd369bc-aa82-4ff3-97de-514ae3000ee0",
                "name": "example.com",
                "created_at": "2023-03-28 17:12:02.059593+00",
                "status": "not_started",
                "open_tracking": True,
                "click_tracking": True,
                "tracking_subdomain": "links",
                "records": [
                    {
                        "record": "DKIM",
                        "name": "nhapbbryle57yxg3fbjytyodgbt2kyyg._domainkey",
                        "value": "nhapbbryle57yxg3fbjytyodgbt2kyyg.dkim.amazonses.com.",
                        "type": "CNAME",
                        "status": "not_started",
                        "ttl": "Auto",
                    },
                    {
                        "record": "Tracking",
                        "name": "links.example.com",
                        "value": "links1.example.com",
                        "type": "CNAME",
                        "ttl": "Auto",
                        "status": "not_started",
                    },
                    {
                        "record": "TrackingCAA",
                        "name": "",
                        "value": '0 issue "amazon.com"',
                        "type": "CAA",
                        "ttl": "Auto",
                        "status": "not_started",
                    },
                ],
                "region": "us-east-1",
            }
        )

        create_params: i10.Domains.CreateParams = {
            "name": "example.com",
            "region": "us-east-1",
            "tracking_subdomain": "links",
            "click_tracking": True,
            "open_tracking": True,
        }
        domain: i10.Domains.CreateDomainResponse = i10.Domains.create(
            params=create_params
        )
        assert domain["id"] == "4dd369bc-aa82-4ff3-97de-514ae3000ee0"
        assert domain["open_tracking"] is True
        assert domain["click_tracking"] is True
        assert domain["tracking_subdomain"] == "links"
        tracking_record = next(
            (r for r in (domain["records"] or []) if r["record"] == "Tracking"), None
        )
        assert tracking_record is not None
        assert tracking_record["name"] == "links.example.com"
        assert tracking_record["value"] == "links1.example.com"
        assert tracking_record["type"] == "CNAME"
        tracking_caa_record = next(
            (r for r in (domain["records"] or []) if r["record"] == "TrackingCAA"),
            None,
        )
        assert tracking_caa_record is not None
        assert tracking_caa_record["type"] == "CAA"
        assert tracking_caa_record["value"] == '0 issue "amazon.com"'

    def test_domains_get_with_tracking_fields(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
                "name": "example.com",
                "status": "not_started",
                "created_at": "2023-04-26 20:21:26.347412+00",
                "region": "us-east-1",
                "open_tracking": True,
                "click_tracking": True,
                "tracking_subdomain": "links",
                "records": [
                    {
                        "record": "Tracking",
                        "name": "links.example.com",
                        "value": "links1.example.com",
                        "type": "CNAME",
                        "ttl": "Auto",
                        "status": "verified",
                    },
                    {
                        "record": "TrackingCAA",
                        "name": "",
                        "value": '0 issue "amazon.com"',
                        "type": "CAA",
                        "ttl": "Auto",
                        "status": "verified",
                    },
                ],
            }
        )

        domain = i10.Domains.get(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206",
        )
        assert domain["id"] == "d91cd9bd-1176-453e-8fc1-35364d380206"
        assert domain["open_tracking"] is True
        assert domain["click_tracking"] is True
        assert domain["tracking_subdomain"] == "links"
        tracking_caa_record = next(
            (r for r in (domain["records"] or []) if r["record"] == "TrackingCAA"),
            None,
        )
        assert tracking_caa_record is not None
        assert tracking_caa_record["type"] == "CAA"

    def test_domains_update(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "479e3145-dd38-476b-932c-529ceb705947",
            }
        )

        params: i10.Domains.UpdateParams = {
            "id": "479e3145-dd38-476b-932c-529ceb705947",
            "open_tracking": True,
            "click_tracking": True,
            "tls": "opportunistic",
        }
        domain = i10.Domains.update(params)
        assert_type(domain, i10.Domains.UpdateDomainResponse)
        assert domain["object"] == "domain"
        assert domain["id"] == "479e3145-dd38-476b-932c-529ceb705947"

    def test_domains_update_with_tracking_subdomain(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "479e3145-dd38-476b-932c-529ceb705947",
            }
        )

        params: i10.Domains.UpdateParams = {
            "id": "479e3145-dd38-476b-932c-529ceb705947",
            "tracking_subdomain": "links",
        }
        domain = i10.Domains.update(params)
        assert domain["id"] == "479e3145-dd38-476b-932c-529ceb705947"

    def test_should_update_domains_raise_exception_when_no_content(self) -> None:
        self.set_mock_json(None)
        params: i10.Domains.UpdateParams = {
            "id": "479e3145-dd38-476b-932c-529ceb705947",
            "open_tracking": True,
            "click_tracking": True,
        }
        with self.assertRaises(NoContentError):
            _ = i10.Domains.update(params)

    def test_domains_list_with_pagination_params(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": True,
                "data": [
                    {
                        "id": "domain-1",
                        "name": "example1.com",
                        "status": "verified",
                        "created_at": "2023-04-26 20:21:26.347412+00",
                        "region": "us-east-1",
                    },
                    {
                        "id": "domain-2",
                        "name": "example2.com",
                        "status": "not_started",
                        "created_at": "2023-04-27 20:21:26.347412+00",
                        "region": "us-west-2",
                    },
                ],
            }
        )

        params: i10.Domains.ListParams = {"limit": 10, "after": "previous-domain-id"}
        domains: i10.Domains.ListResponse = i10.Domains.list(params=params)
        assert domains["object"] == "list"
        assert domains["has_more"] is True
        assert len(domains["data"]) == 2
        assert domains["data"][0]["id"] == "domain-1"
        assert domains["data"][1]["id"] == "domain-2"

    def test_domains_list_with_before_param(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "domain-3",
                        "name": "example3.com",
                        "status": "verified",
                        "created_at": "2023-04-25 20:21:26.347412+00",
                        "region": "eu-west-1",
                    }
                ],
            }
        )

        params: i10.Domains.ListParams = {"limit": 5, "before": "later-domain-id"}
        domains: i10.Domains.ListResponse = i10.Domains.list(params=params)
        assert domains["object"] == "list"
        assert domains["has_more"] is False
        assert len(domains["data"]) == 1
        assert domains["data"][0]["id"] == "domain-3"

    def test_domains_create_returns_capabilities(self) -> None:
        self.set_mock_json(
            {
                "id": "4dd369bc-aa82-4ff3-97de-514ae3000ee0",
                "name": "example.com",
                "created_at": "2026-03-28 17:12:02.059593+00",
                "status": "not_started",
                "capabilities": {"sending": "enabled", "receiving": "enabled"},
                "records": [],
                "region": "us-east-1",
            }
        )

        params: i10.Domains.CreateParams = {
            "name": "example.com",
            "capabilities": {"receiving": "enabled"},
        }
        domain = i10.Domains.create(params)
        assert_type(domain["capabilities"], i10.DomainCapabilities)
        assert domain["capabilities"]["sending"] == "enabled"
        assert domain["capabilities"]["receiving"] == "enabled"

    def test_domains_get_returns_capabilities(self) -> None:
        self.set_mock_json(
            {
                "object": "domain",
                "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
                "name": "example.com",
                "status": "not_started",
                "created_at": "2026-04-26 20:21:26.347412+00",
                "region": "us-east-1",
                "capabilities": {"sending": "enabled", "receiving": "disabled"},
                "records": [],
            }
        )

        domain = i10.Domains.get(domain_id="d91cd9bd-1176-453e-8fc1-35364d380206")
        assert_type(domain["capabilities"], i10.DomainCapabilities)
        assert domain["capabilities"]["sending"] == "enabled"
        assert domain["capabilities"]["receiving"] == "disabled"

    def test_domains_list_returns_capabilities(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "id": "d91cd9bd-1176-453e-8fc1-35364d380206",
                        "name": "example.com",
                        "status": "not_started",
                        "created_at": "2026-04-26 20:21:26.347412+00",
                        "region": "us-east-1",
                        "capabilities": {
                            "sending": "enabled",
                            "receiving": "disabled",
                        },
                    }
                ],
            }
        )

        domains = i10.Domains.list()
        assert_type(domains["data"][0]["capabilities"], i10.DomainCapabilities)
        assert domains["data"][0]["capabilities"]["sending"] == "enabled"
        assert domains["data"][0]["capabilities"]["receiving"] == "disabled"


class TestDomainsRequestBody(TestCase):
    def setUp(self) -> None:
        self.previous_api_key = i10.api_key
        i10.api_key = "i10_live_123"
        self.mock_client = create_autospec(HTTPClient, instance=True)
        self.mock_client.request.return_value = (
            b'{"object": "domain", "id": "479e3145-dd38-476b-932c-529ceb705947"}',
            200,
            {"Content-Type": "application/json"},
        )
        self.previous_http_client = i10.default_http_client
        i10.default_http_client = self.mock_client

    def tearDown(self) -> None:
        i10.default_http_client = self.previous_http_client
        i10.api_key = self.previous_api_key

    def test_verify_sends_forge_scope(self) -> None:
        params: i10.Domains.VerifyParams = {"scope": ["forge"]}
        i10.Domains.verify(
            domain_id="d91cd9bd-1176-453e-8fc1-35364d380206", params=params
        )

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["json"] == {"scope": ["forge"]}

    def test_verify_sends_empty_body_without_scope(self) -> None:
        i10.Domains.verify(domain_id="d91cd9bd-1176-453e-8fc1-35364d380206")

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["json"] == {}

    def test_create_sends_tls_and_capabilities(self) -> None:
        params: i10.Domains.CreateParams = {
            "name": "example.com",
            "tls": "enforced",
            "capabilities": {"sending": "enabled", "receiving": "enabled"},
        }
        self.mock_client.request.return_value = (
            b'{"id": "4dd369bc-aa82-4ff3-97de-514ae3000ee0", "name": "example.com",'
            b' "created_at": "2026-03-28 17:12:02.059593+00", "status": "not_started",'
            b' "region": "us-east-1", "records": [],'
            b' "capabilities": {"sending": "enabled", "receiving": "enabled"}}',
            200,
            {"Content-Type": "application/json"},
        )
        domain = i10.Domains.create(params)
        assert domain["capabilities"]["receiving"] == "enabled"

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "post"
        assert kwargs["url"] == f"{i10.api_url}/domains"
        assert kwargs["json"] == {
            "name": "example.com",
            "tls": "enforced",
            "capabilities": {"sending": "enabled", "receiving": "enabled"},
        }

    def test_update_sends_a_single_capability(self) -> None:
        params: i10.Domains.UpdateParams = {
            "id": "479e3145-dd38-476b-932c-529ceb705947",
            "capabilities": {"receiving": "enabled"},
        }
        i10.Domains.update(params)

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "patch"
        assert (
            kwargs["url"]
            == f"{i10.api_url}/domains/479e3145-dd38-476b-932c-529ceb705947"
        )
        assert kwargs["json"]["capabilities"] == {"receiving": "enabled"}

    def test_get_connect_link_sends_get_to_connect_link_path(self) -> None:
        self.mock_client.request.return_value = (
            b'{"object": "connect_link", "supported": false}',
            200,
            {"Content-Type": "application/json"},
        )
        i10.Domains.get_connect_link(domain_id="479e3145-dd38-476b-932c-529ceb705947")

        _, kwargs = self.mock_client.request.call_args
        assert kwargs["method"] == "get"
        assert (
            kwargs["url"]
            == f"{i10.api_url}/domains/479e3145-dd38-476b-932c-529ceb705947/connect-link"
        )
