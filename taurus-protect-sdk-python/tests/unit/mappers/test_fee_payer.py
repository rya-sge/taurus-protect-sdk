"""Unit tests for the fee payer mapper (FeePayerService._map_fee_payer).

Fixtures are generated envelopes built from wire JSON, so a test cannot feed a field the wire
does not have. The mapper used to read ``address``, ``balance``, ``status`` and ``updated_at``,
none of which exist; they were always empty and ``status`` always read ``"active"``.
"""

from datetime import datetime, timezone
from unittest.mock import MagicMock

from taurus_protect._internal.openapi.models.tgvalidatord_fee_payer_envelope import (
    TgvalidatordFeePayerEnvelope,
)
from taurus_protect.models.staking import (
    FeePayer,
    FeePayerEth,
    FeePayerEthLocal,
    FeePayerEthRemote,
    FeePayerInfo,
)
from taurus_protect.services.fee_payer_service import FeePayerService

LOCAL_ROW = {
    "id": "fp-1",
    "tenantId": "7",
    "blockchain": "ETH",
    "network": "mainnet",
    "name": "gas station",
    "creationDate": "2024-01-15T10:30:00Z",
    "feePayer": {
        "blockchain": "ETH",
        "eth": {
            "kind": "local",
            "local": {
                "addressId": "42",
                "forwarderAddressId": "43",
                "autoApprove": True,
                "creatorAddressId": "44",
                "forwarderKind": "OpenZeppelinForwarder",
            },
        },
    },
}


def _map(row: dict) -> FeePayer:
    service = FeePayerService(api_client=MagicMock(), fee_payers_api=MagicMock())
    result = service._map_fee_payer(TgvalidatordFeePayerEnvelope.from_dict(row))
    assert result is not None
    return result


class TestMapFeePayer:
    def test_maps_every_wire_field(self) -> None:
        assert _map(LOCAL_ROW) == FeePayer(
            id="fp-1",
            tenant_id="7",
            blockchain="ETH",
            network="mainnet",
            name="gas station",
            created_at=datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc),
            fee_payer_info=FeePayerInfo(
                blockchain="ETH",
                eth=FeePayerEth(
                    kind="local",
                    local=FeePayerEthLocal(
                        address_id="42",
                        forwarder_address_id="43",
                        auto_approve=True,
                        creator_address_id="44",
                        forwarder_kind="OpenZeppelinForwarder",
                    ),
                ),
            ),
        )

    def test_maps_a_remote_fee_payer_without_its_secrets(self) -> None:
        row = {
            "id": "fp-2",
            "feePayer": {
                "blockchain": "ETH",
                "eth": {
                    "kind": "remote",
                    "remote": {
                        "url": "https://relay.example",
                        "username": "relay",
                        "password": "hunter2",
                        "privateKey": "deadbeef",
                        "fromAddressId": "5",
                        "forwarderAddress": "0xf0",
                        "forwarderAddressId": "6",
                        "creatorAddress": "0xc0",
                        "creatorAddressId": "7",
                    },
                },
            },
        }
        remote = _map(row).fee_payer_info.eth.remote
        assert remote == FeePayerEthRemote(
            url="https://relay.example",
            username="relay",
            from_address_id="5",
            forwarder_address="0xf0",
            forwarder_address_id="6",
            creator_address="0xc0",
            creator_address_id="7",
        )
        assert "hunter2" not in repr(remote) and "deadbeef" not in repr(remote)

    def test_keeps_an_unknown_forwarder_kind_raw(self) -> None:
        row = {"id": "fp-3", "feePayer": {"eth": {"local": {"forwarderKind": "NewForwarder"}}}}
        assert _map(row).fee_payer_info.eth.local.forwarder_kind == "NewForwarder"

    def test_handles_a_row_with_only_an_id(self) -> None:
        result = _map({"id": "fp-4"})
        assert result == FeePayer(id="fp-4")

    def test_returns_none_for_none(self) -> None:
        service = FeePayerService(api_client=MagicMock(), fee_payers_api=MagicMock())
        assert service._map_fee_payer(None) is None

    def test_returns_none_when_no_id(self) -> None:
        service = FeePayerService(api_client=MagicMock(), fee_payers_api=MagicMock())
        assert service._map_fee_payer(TgvalidatordFeePayerEnvelope.from_dict({"name": "x"})) is None
