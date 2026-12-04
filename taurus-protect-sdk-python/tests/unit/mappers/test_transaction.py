"""Transaction mapper, from wire JSON.

Until 1.1.0 ``block_height`` and the record time read fields the API does not send (``block_height``,
``block_number``, ``created_at``), so they were always empty; the wire has ``block`` and
``receptionDate``. ``wallet_id``, ``address_id``, ``block_hash`` and ``confirmations`` had no wire
field at all. Fixtures are generated transactions built from wire JSON.
"""

from datetime import datetime, timezone

from taurus_protect._internal.openapi.models.tgvalidatord_transaction import TgvalidatordTransaction
from taurus_protect.mappers.transaction import map_transaction, map_transactions

ISO = "2024-06-15T12:00:00Z"
T = datetime(2024, 6, 15, 12, 0, tzinfo=timezone.utc)


class TestMapTransaction:
    def test_maps_every_wire_field(self) -> None:
        dto = TgvalidatordTransaction.from_dict(
            {
                "id": "tx-1",
                "uniqueId": "u-1",
                "transactionId": "t-1",
                "requestId": "r-1",
                "hash": "0xabc",
                "direction": "outgoing",
                "type": "transfer",
                "status": "CONFIRMED",
                "currency": "ETH",
                "blockchain": "ETH",
                "network": "mainnet",
                "amount": "1000",
                "amountMainUnit": "0.000000000000001",
                "fee": "21000",
                "feeMainUnit": "0.000000000000021",
                "block": "20000000",
                "confirmationBlock": "20000012",
                "isConfirmed": True,
                "receptionDate": ISO,
                "confirmationDate": ISO,
                "sources": [
                    {
                        "address": "0xfrom",
                        "label": "hot",
                        "amount": "1000",
                        "internalAddressId": "42",
                    }
                ],
                "destinations": [
                    {"address": "0xto", "whitelistedAddressId": "7", "type": "whitelisted"}
                ],
            }
        )
        tx = map_transaction(dto)
        assert (tx.id, tx.unique_id, tx.transaction_id, tx.request_id, tx.tx_hash) == (
            "tx-1",
            "u-1",
            "t-1",
            "r-1",
            "0xabc",
        )
        assert (tx.direction, tx.type, tx.status, tx.network) == (
            "outgoing",
            "transfer",
            "CONFIRMED",
            "mainnet",
        )
        assert (tx.amount, tx.fee, tx.fee_main_unit) == ("1000", "21000", "0.000000000000021")
        assert (tx.block_height, tx.confirmation_block, tx.is_confirmed) == (
            20000000,
            "20000012",
            True,
        )
        assert (tx.reception_date, tx.confirmed_at) == (T, T)
        assert [(s.address, s.label, s.internal_address_id) for s in tx.sources] == [
            ("0xfrom", "hot", "42")
        ]
        assert [(d.address, d.whitelisted_address_id, d.type) for d in tx.destinations] == [
            ("0xto", "7", "whitelisted")
        ]

    def test_handles_a_transaction_with_only_an_id(self) -> None:
        tx = map_transaction(TgvalidatordTransaction.from_dict({"id": "tx-2"}))
        assert tx.id == "tx-2"
        assert tx.block_height is None and tx.reception_date is None
        assert tx.sources == [] and tx.destinations == []


class TestMapTransactions:
    def test_maps_list(self) -> None:
        dtos = [
            TgvalidatordTransaction.from_dict({"id": "a"}),
            TgvalidatordTransaction.from_dict({"id": "b"}),
        ]
        assert [t.id for t in map_transactions(dtos)] == ["a", "b"]

    def test_empty(self) -> None:
        assert map_transactions(None) == [] and map_transactions([]) == []
