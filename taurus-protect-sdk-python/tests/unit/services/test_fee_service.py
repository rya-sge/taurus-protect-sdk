"""FeeService over the real generated client: one current fee per currency, read from the wire."""

from __future__ import annotations

import pytest

from taurus_protect._internal.openapi import FeeApi
from taurus_protect.errors import ServerError
from taurus_protect.services.fee_service import FeeService
from tests.unit.transport_stub import Reply, StubTransport, api_client


def _service() -> FeeService:
    ac = api_client()
    return FeeService(ac, FeeApi(ac))


def test_list_returns_every_fee_from_the_wire() -> None:
    # Until 1.1.0 list() matched rows on a `currency` field the rows do not have: always [].
    reply = {
        "result": [
            {
                "currencyId": "c-eth",
                "value": "21000",
                "denom": "wei",
                "currencyInfo": {"id": "c-eth", "symbol": "ETH"},
            },
            {"currencyId": "c-btc", "value": "12", "denom": "sat/vB"},
        ]
    }
    with StubTransport(reply) as transport:
        fees = _service().list()

    assert [(f.currency_id, f.value, f.denom) for f in fees] == [
        ("c-eth", "21000", "wei"),
        ("c-btc", "12", "sat/vB"),
    ]
    assert fees[0].currency_info.symbol == "ETH"
    assert transport.last.path == "/api/rest/v2/fees"


def test_list_empty() -> None:
    with StubTransport({}):
        assert _service().list() == []


def test_list_maps_a_server_error() -> None:
    with StubTransport(Reply({"message": "boom"}, status=500)):
        with pytest.raises(ServerError):
            _service().list()


def test_estimate_is_gone() -> None:
    # It could only ever return an empty estimate; no other SDK has it.
    assert not hasattr(FeeService, "estimate")
