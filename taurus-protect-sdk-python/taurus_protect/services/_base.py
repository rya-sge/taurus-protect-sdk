"""Base service class for Taurus-PROTECT SDK."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING, Any

from taurus_protect.errors import (
    APIError,
    ConfigurationError,
    IntegrityError,
    RequestMetadataError,
    WhitelistError,
    map_http_error,
)
from taurus_protect.models.pagination import CursorRequest

if TYPE_CHECKING:
    pass  # Import types for type checking only

# Errors that must reach the caller exactly as raised: an APIError is already mapped, and
# the others are verdicts this SDK reached about a response or about its own configuration,
# not transport failures. IntegrityError (with ContainerIntegrityError), WhitelistError,
# RequestMetadataError (with UnverifiedMetadataError) and ConfigurationError are plain
# Exceptions, so mapping them would turn them into ServerError(500), whose is_retryable()
# is True: a caller following the documented pattern would retry a suspected forgery, and
# on a create path, whose request already exists server-side, create a second one.
# ValueError is the SDK's argument-validation error. TypeScript's counterpart is
# ``isPassThroughSdkError`` (src/services/base.ts); it differs only where the SDKs' types do:
# it names PaginationError, which Python raises as an APIError, and no ValueError, since
# TypeScript's argument errors are an APIError subclass.
PASS_THROUGH_ERRORS = (
    APIError,
    IntegrityError,
    WhitelistError,
    RequestMetadataError,
    ConfigurationError,
    ValueError,
)


class BaseService:
    """
    Base class for all service implementations.

    Provides common error handling. Pagination is built by the helpers in
    ``taurus_protect.models.pagination``, never here.
    """

    def __init__(self, api_client: Any) -> None:
        """
        Initialize base service.

        Args:
            api_client: The OpenAPI client instance.
        """
        self._api_client = api_client

    def _handle_error(self, error: Exception) -> APIError:
        """
        Convert API exceptions to domain errors.

        Every service funnel is ``except Exception as e: raise self._handle_error(e) from e``.
        An error in ``PASS_THROUGH_ERRORS`` is RE-RAISED here unchanged rather than mapped,
        so the classification lives in this one place: a funnel cannot relabel an integrity
        failure as a retryable server error by forgetting a type in a tuple of its own.

        Args:
            error: The original exception.

        Returns:
            Appropriate APIError subclass.

        Raises:
            Exception: ``error`` itself, when it is one of ``PASS_THROUGH_ERRORS``.
        """
        if isinstance(error, PASS_THROUGH_ERRORS):
            raise error
        # Handle OpenAPI generated exceptions
        status_code = getattr(error, "status", 500)
        message = str(error)

        # Try to extract error details from response body
        body = getattr(error, "body", None)
        error_code = None

        if body and isinstance(body, dict):
            message = body.get("message", message)
            # "code" is the numeric HTTP status; the application code is "error_code".
            error_code = body.get("error_code")

        # Check for retry-after header (rate limiting)
        retry_after = None
        headers = getattr(error, "headers", {})
        if headers and "Retry-After" in headers:
            try:
                retry_after = timedelta(seconds=int(headers["Retry-After"]))
            except (ValueError, TypeError):
                pass

        return map_http_error(
            status_code=status_code,
            message=message,
            error_code=error_code,
            retry_after=retry_after,
            original_error=error,
        )

    @staticmethod
    def _request_cursor_body(request: CursorRequest) -> Any:
        """The generated ``RequestCursor`` for operations that take the cursor in the body."""
        from taurus_protect._internal.openapi.models.tgvalidatord_request_cursor import (
            TgvalidatordRequestCursor,
        )

        return TgvalidatordRequestCursor(
            current_page=request.current_page,
            page_request=request.page_request,
            page_size=str(request.page_size),
        )

    @staticmethod
    def _validate_required(value: Any, name: str) -> None:
        """
        Validate that a required value is not empty.

        Args:
            value: The value to validate.
            name: Parameter name for error message.

        Raises:
            ValueError: If value is None or empty string.
        """
        if value is None:
            raise ValueError(f"{name} cannot be None")
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"{name} cannot be empty")
