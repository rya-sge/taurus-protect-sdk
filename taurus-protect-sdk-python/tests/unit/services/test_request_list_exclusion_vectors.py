"""The request-list verification contract shared by the four SDKs.

A row whose metadata fails verification is excluded AND named on the result with a reason (it
used to be only logged, which no caller can read); rows returned with none surviving is an
IntegrityError, never a confident empty page.
"""

import json
from pathlib import Path

import pytest

from taurus_protect._internal.openapi import RequestsApi
from taurus_protect.errors import IntegrityError
from taurus_protect.services.request_service import RequestService
from tests.unit.transport_stub import StubTransport, api_client

VECTORS_PATH = Path(__file__).resolve().parents[4] / "scripts" / "resources" / "request-list-exclusion-vectors.json"


def _load() -> dict:
    if not VECTORS_PATH.is_file():
        raise AssertionError(f"shared request-list exclusion vectors missing: {VECTORS_PATH}")
    with VECTORS_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


_DOC = _load()


def test_counts_match_the_file() -> None:
    assert _DOC["counts"] == {"pages": 7}
    assert len(_DOC["pages"]) == 7


@pytest.mark.parametrize("method", ["list", "get_for_approval"])
@pytest.mark.parametrize("page", _DOC["pages"], ids=lambda p: p["description"])
def test_page(page: dict, method: str) -> None:
    ac = api_client()
    service = RequestService(ac, RequestsApi(ac))
    expect = page["expect"]
    with StubTransport({"result": page["rows"]}):
        if expect["error"]:
            with pytest.raises(IntegrityError):
                getattr(service, method)()
            return
        result = getattr(service, method)()

    assert [str(r.id) for r in result.requests] == expect["kept"]
    assert [x.id for x in result.excluded_unverified] == expect["excluded"]
    assert all(x.reason for x in result.excluded_unverified)
