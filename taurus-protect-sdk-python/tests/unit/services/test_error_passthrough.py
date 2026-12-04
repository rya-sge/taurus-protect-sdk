"""A verdict this SDK reached must never come back as a retryable server error.

IntegrityError, WhitelistError, RequestMetadataError and ConfigurationError are plain
Exceptions, not APIErrors. A funnel that mapped one of them through ``_handle_error`` turned
it into ServerError(500), whose ``is_retryable()`` is True, so a caller following the
documented pattern would retry a suspected forgery. Each funnel used to carry its own tuple
of types to let through, and the tuples had drifted (some named only APIError). The rule now
lives in ``BaseService._handle_error``, and every funnel is the one line
``raise self._handle_error(e) from e``.

Same contract as TypeScript's ``isPassThroughSdkError`` (src/services/base.ts), pinned there
by tests/unit/services/base-service-error-passthrough.test.ts.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, Tuple
from unittest.mock import MagicMock

import pytest

from taurus_protect._internal.openapi.api.blockchain_api import BlockchainApi
from taurus_protect._internal.openapi.exceptions import ApiException
from taurus_protect.errors import (
    APIError,
    ConfigurationError,
    ContainerIntegrityError,
    IntegrityError,
    RequestMetadataError,
    ServerError,
    UnverifiedMetadataError,
    WhitelistError,
)
from taurus_protect.services._base import BaseService
from taurus_protect.services.blockchain_service import BlockchainService

VERDICTS = [
    IntegrityError("hash mismatch"),
    ContainerIntegrityError("rules container cannot be interpreted"),
    WhitelistError("group threshold not met"),
    RequestMetadataError("no such key"),
    UnverifiedMetadataError("metadata not verified"),
    ConfigurationError("no SuperAdmin keys"),
    ValueError("limit must be positive"),
    APIError("already mapped", code=404),
]


@pytest.mark.parametrize("error", VERDICTS, ids=lambda e: type(e).__name__)
def test_handle_error_re_raises_a_verdict_unchanged(error: Exception) -> None:
    with pytest.raises(type(error)) as raised:
        BaseService(MagicMock())._handle_error(error)
    assert raised.value is error


def test_handle_error_still_maps_a_transport_failure() -> None:
    mapped = BaseService(MagicMock())._handle_error(ApiException(status=503, reason="Service Unavailable"))
    assert isinstance(mapped, ServerError)
    assert mapped.is_retryable()


def test_handle_error_still_maps_a_transport_failure_underneath_the_client() -> None:
    mapped = BaseService(MagicMock())._handle_error(ConnectionResetError("peer reset"))
    assert isinstance(mapped, ServerError)
    assert mapped.is_retryable()


@pytest.mark.parametrize(
    "defect",
    [TypeError("unsupported operand"), AttributeError("no attribute 'x'"), KeyError("missing")],
    ids=lambda e: type(e).__name__,
)
def test_handle_error_re_raises_a_defect_as_itself(defect: Exception) -> None:
    # Mapped, a bug became ServerError(500), whose is_retryable() is True: retried and read as
    # an outage. It must surface as what it is.
    with pytest.raises(type(defect)) as raised:
        BaseService(MagicMock())._handle_error(defect)
    assert raised.value is defect


@pytest.mark.parametrize("error", VERDICTS, ids=lambda e: type(e).__name__)
def test_a_service_funnel_delivers_the_verdict_itself(error: Exception) -> None:
    # BlockchainService's funnel used to let through APIError alone, so every other verdict
    # here came back as ServerError(500).
    api = MagicMock(spec=BlockchainApi)
    api.blockchain_service_get_blockchains.side_effect = error
    with pytest.raises(type(error)) as raised:
        BlockchainService(MagicMock(), api).list()
    assert raised.value is error
    if isinstance(error, APIError):
        assert not error.is_retryable()


# ``except Exception`` blocks in services/ that are NOT the one-line funnel, with the reason.
# Keyed by (path relative to services/, enclosing function).
ALLOWED_OTHER_HANDLERS: Dict[Tuple[str, str], str] = {
    ("contract_whitelisting_service.py", "get_attribute"): "a 404 is an answer (None), not an error",
    ("health_service.py", "check"): "an APIError is reported as an unhealthy status",
    ("whitelisted_address_service.py", "approve"): "a failed verified read refuses to sign (IntegrityError)",
    ("whitelisted_asset_service.py", "approve"): "a failed verified read refuses to sign (IntegrityError)",
}

SERVICES = Path(__file__).resolve().parents[3] / "taurus_protect" / "services"


def _is_the_funnel(handler: ast.ExceptHandler) -> bool:
    if handler.name is None or len(handler.body) != 1:
        return False
    stmt = handler.body[0]
    return (
        isinstance(stmt, ast.Raise)
        and ast.unparse(stmt.exc) == f"self._handle_error({handler.name})"
        and stmt.cause is not None
        and ast.unparse(stmt.cause) == handler.name
    )


def _other_handlers() -> Dict[Tuple[str, str], int]:
    found: Dict[Tuple[str, str], int] = {}
    for path in sorted(SERVICES.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                if (
                    isinstance(node, ast.ExceptHandler)
                    and isinstance(node.type, ast.Name)
                    and node.type.id == "Exception"
                    and not _is_the_funnel(node)
                ):
                    key = (path.relative_to(SERVICES).as_posix(), fn.name)
                    found[key] = found.get(key, 0) + 1
    return found


def test_every_catch_all_in_services_is_the_one_line_funnel() -> None:
    # A per-funnel isinstance tuple is how the drift started: each funnel decided for itself
    # which errors to let through. A new handler that needs a different shape belongs in
    # ALLOWED_OTHER_HANDLERS, with the reason.
    assert SERVICES.is_dir(), SERVICES
    assert set(_other_handlers()) == set(ALLOWED_OTHER_HANDLERS)
