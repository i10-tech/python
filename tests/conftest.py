from typing import Any
from unittest import TestCase
from unittest.mock import AsyncMock, MagicMock, patch

import i10

# flake8: noqa


class I10BaseTest(TestCase):
    def setUp(self) -> None:
        i10.api_key = "i10_live_123"
        i10.default_http_client = i10.RequestsClient()
        self.patcher = patch("i10.request.Request.make_request")
        self.mock = self.patcher.start()

    def tearDown(self) -> None:
        self.patcher.stop()

    def set_mock_json(self, mock_json: Any) -> None:
        """Auxiliary function to set the mock json return value"""
        self.mock.return_value = mock_json

    def set_mock_text(self, mock_text: str) -> None:
        """Auxiliary function to set the mock text return value"""
        self.mock.text = mock_text

    def set_magic_mock_obj(self, magic_mock_obj: MagicMock) -> None:
        """Auxiliary function to set the mock object"""
        self.mock.return_value = magic_mock_obj


class AsyncI10BaseTest:
    def setup_method(self) -> None:
        i10.api_key = "i10_live_123"
        self.patcher = patch(
            "i10.async_request.AsyncRequest.make_request",
            new_callable=AsyncMock,
        )
        self.mock = self.patcher.start()

    def teardown_method(self) -> None:
        self.patcher.stop()

    def set_mock_json(self, mock_json: Any) -> None:
        """Auxiliary function to set the mock json return value"""
        self.mock.return_value = mock_json

    def set_mock_text(self, mock_text: str) -> None:
        """Auxiliary function to set the mock text return value"""
        self.mock.text = mock_text
