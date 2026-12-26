"""i10 Exceptions module.

This module defines the base types for platform-wide error
codes as outlined in https://docs.i10.tech/api-reference/introduction#errors.
"""

from typing import Any, Dict, NoReturn, Optional, Union


class I10Error(Exception):
    """Base class for all errors raised by i10 SDK.
    This is the parent class of all exceptions (server side)
    raised by the i10 SDK. Developers can simply catch
    this class and inspect its `code` to implement more specific
    error handling. Note that for some client-side errors ie:
    some method argument missing, a ValueError would be raised.

    Args:
        code: A string error indicating the HTTP status code
        attributed to that Error.
        message: A human-readable error message string.
        suggested_action: A suggested action path to help the user.
        error_type: Maps to the `type` field from the i10 API
    """

    def __init__(
        self,
        code: Union[str, int],
        error_type: str,
        message: str,
        suggested_action: str,
        headers: Optional[Dict[str, str]] = None,
    ):
        Exception.__init__(self, message)
        self.code = code
        self.message = message
        self.suggested_action = suggested_action
        self.error_type = error_type
        self.headers = headers or {}

    def __reduce__(self) -> Any:
        # Exception.args does not contain all of our constructor arguments.
        return (Exception.__new__, (type(self), *self.args), self.__dict__)


class MissingApiKeyError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        suggested_action = """Include the following header
        Authorization: Bearer YOUR_API_KEY in the request."""

        message = "Missing API key in the authorization header."

        I10Error.__init__(
            self,
            message=message,
            suggested_action=suggested_action,
            code=code,
            error_type=error_type,
            headers=headers,
        )


class InvalidApiKeyError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        suggested_action = """Generate a new API key in the dashboard."""

        I10Error.__init__(
            self,
            message=message,
            suggested_action=suggested_action,
            code=code,
            error_type=error_type,
            headers=headers,
        )


class ValidationError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        default_message = """
        The request body is missing one or more required fields."""

        suggested_action = (
            "Check the error message for details on what needs to be fixed."
        )

        if message == "":
            message = default_message

        I10Error.__init__(
            self,
            code=code or "400",
            message=message,
            suggested_action=suggested_action,
            error_type=error_type,
            headers=headers,
        )


class MissingRequiredFieldsError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        default_message = """
        The request body is missing one or more required fields."""

        suggested_action = """Check the error message
        to see the list of missing fields."""

        if message == "":
            message = default_message

        I10Error.__init__(
            self,
            code=code or "422",
            message=message,
            suggested_action=suggested_action,
            error_type=error_type,
            headers=headers,
        )


class ApplicationError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        default_message = """
        Something went wrong."""

        suggested_action = """Contact i10 support."""

        if message == "":
            message = default_message

        I10Error.__init__(
            self,
            code=code or "500",
            message=message,
            suggested_action=suggested_action,
            error_type=error_type,
            headers=headers,
        )


class RateLimitError(I10Error):
    """see https://docs.i10.tech/api-reference/introduction#errors"""

    def __init__(
        self,
        message: str,
        error_type: str,
        code: Union[str, int],
        headers: Optional[Dict[str, str]] = None,
    ):
        suggested_action = """Reduce your request rate or wait before retrying. """
        suggested_action += """Check the response headers for rate limit information."""

        I10Error.__init__(
            self,
            code=code or "429",
            message=message,
            suggested_action=suggested_action,
            error_type=error_type,
            headers=headers,
        )


# Dict with error code -> error type mapping
ERRORS: Dict[str, Dict[str, Any]] = {
    "400": {"validation_error": ValidationError},
    "422": {
        # API docs use singular `missing_required_field`; keep plural as alias.
        "missing_required_field": MissingRequiredFieldsError,
        "missing_required_fields": MissingRequiredFieldsError,
        "validation_error": ValidationError,
    },
    "401": {
        "missing_api_key": MissingApiKeyError,
        "validation_error": ValidationError,
    },
    "403": {
        "invalid_api_key": InvalidApiKeyError,
        "validation_error": ValidationError,
    },
    "429": {
        "rate_limit_exceeded": RateLimitError,
        "daily_quota_exceeded": RateLimitError,
        "monthly_quota_exceeded": RateLimitError,
    },
    "500": {"application_error": ApplicationError},
}


def raise_for_code_and_type(
    code: Union[str, int],
    error_type: str,
    message: str,
    headers: Optional[Dict[str, str]] = None,
) -> NoReturn:
    """Raise the appropriate error based on the code and type.

    Args:
        code (str): The error code
        error_type (str): The error type
        message (str): The error message
        headers (Optional[Dict[str, str]]): The HTTP response headers

    Raises:
        I10Error: If it is a i10 err
            or
        ValidationError: If the error type is validation_error
            or
        MissingRequiredFieldsError: If the error type is missing_required_field
            (or legacy missing_required_fields)
            or
        MissingApiKeyError: If the error type is missing_api_key
            or
        InvalidApiKeyError: If the error type is invalid_api_key
            or
        RateLimitError: If the error type is rate_limit_exceeded, daily_quota_exceeded, or monthly_quota_exceeded
            or
        ApplicationError: If the error type is application_error
            or
        TypeError: If the error type is not found
    """
    error = ERRORS.get(str(code))

    # Handle the case where the error might be unknown
    if error is None:
        raise I10Error(
            code=code,
            message=message,
            error_type=error_type,
            suggested_action="",
            headers=headers,
        )

    # Raise error from errors list
    error_from_list = error.get(error_type)

    if error_from_list is not None:
        raise error_from_list(
            code=code,
            message=message,
            error_type=error_type,
            headers=headers,
        )
    # defaults to I10Error if finally can't find error type
    raise I10Error(
        code=code,
        message=message,
        error_type=error_type,
        suggested_action="",
        headers=headers,
    )


class NoContentError(Exception):
    """Raised when the response body is empty."""

    def __init__(self) -> None:
        self.message = """No content was returned from the API.
            Please contact i10 support."""
        Exception.__init__(self, self.message)

    def __reduce__(self) -> Any:
        # The constructor takes no arguments, but Exception.args holds the message.
        return (type(self), (), self.__dict__)
