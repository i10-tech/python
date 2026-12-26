import pytest

import i10
from i10.exceptions import NoContentError, ValidationError
from tests.conftest import AsyncI10BaseTest
from tests.security_checks_test import (MEMBER_FINDINGS_ERROR, SDK_CHECK,
                                        SDK_FINDINGS, UNKNOWN_CHECK)

# flake8: noqa

pytestmark = pytest.mark.asyncio


class TestI10SecurityChecksAsync(AsyncI10BaseTest):
    async def test_security_checks_list_async(self) -> None:
        self.set_mock_json(
            {"object": "list", "has_more": False, "data": [SDK_CHECK, UNKNOWN_CHECK]}
        )

        checks: i10.SecurityChecks.ListResponse = (
            await i10.SecurityChecks.list_async()
        )
        assert checks["object"] == "list"
        assert len(checks["data"]) == 2
        self.mock.assert_called_with(url="https://api.i10.tech/security-checks")

    async def test_should_list_security_checks_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.SecurityChecks.list_async()

    async def test_security_checks_get_async(self) -> None:
        self.set_mock_json(SDK_CHECK)

        check: i10.SecurityChecks.GetResponse = (
            await i10.SecurityChecks.get_async("sdks.up_to_date")
        )
        assert check["id"] == "sdks.up_to_date"
        assert check["name"] == "i10 client versions"
        self.mock.assert_called_with(
            url="https://api.i10.tech/security-checks/sdks.up_to_date"
        )

    async def test_should_get_security_check_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.SecurityChecks.get_async("sdks.up_to_date")

    async def test_security_checks_list_findings_async(self) -> None:
        self.set_mock_json(SDK_FINDINGS)

        findings: i10.SecurityChecks.ListFindingsResponse = (
            await i10.SecurityChecks.list_findings_async("sdks.up_to_date")
        )
        assert findings["object"] == "list"
        first, second = findings["data"]
        assert first["object"] == "sdk_version"
        assert first["api_key_names"] == ["billing-worker"]
        assert second["object"] == "sdk_version"
        assert second["caller_count"] is None
        self.mock.assert_called_with(
            url="https://api.i10.tech/security-checks/sdks.up_to_date/findings"
        )

    async def test_security_checks_list_findings_async_encodes_the_id(self) -> None:
        self.set_mock_json(SDK_FINDINGS)

        await i10.SecurityChecks.list_findings_async("a/b?c")
        self.mock.assert_called_with(
            url="https://api.i10.tech/security-checks/a%2Fb%3Fc/findings"
        )

    async def test_list_findings_async_of_a_member_check_raises_validation_error(
        self,
    ) -> None:
        self.set_mock_json(MEMBER_FINDINGS_ERROR)
        with pytest.raises(ValidationError) as ctx:
            _ = await i10.SecurityChecks.list_findings_async("members.mfa_enabled")
        assert ctx.value.code == 403

    async def test_should_list_findings_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.SecurityChecks.list_findings_async("sdks.up_to_date")

    async def test_security_checks_recheck_async(self) -> None:
        self.set_mock_json({"object": "security_check_recheck"})

        resp: i10.SecurityChecks.RecheckResponse = (
            await i10.SecurityChecks.recheck_async()
        )
        assert resp["object"] == "security_check_recheck"
        self.mock.assert_called_with(
            url="https://api.i10.tech/security-checks/recheck"
        )

    async def test_should_recheck_security_checks_async_raise_exception_when_no_content(
        self,
    ) -> None:
        self.set_mock_json(None)
        with pytest.raises(NoContentError):
            _ = await i10.SecurityChecks.recheck_async()
