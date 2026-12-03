"""Taurus-NETWORK settlement, shared-address and collateral shapes, over the real generated client.

Until 1.1.0 these read fields the API does not have: a settlement clip's ``transactions`` (the
transactions are per leg), an asset transfer's ``shared_address_id``/``currency`` (they are the
source/destination shared address and ``currency_id``), a shared address's ``trail`` and
``address_id`` (``trails``, ``internal_address_id``), and a collateral ``percentage`` (it is
``ratio``). Two creates sent those wrong names to the server, so a settlement went out without
its currency or addresses and a lending offer without its collateral ratio.
"""

from __future__ import annotations

import json
from typing import Any

from taurus_protect._internal.openapi import (
    TaurusNetworkLendingApi,
    TaurusNetworkSettlementApi,
    TaurusNetworkSharedAddressAssetApi,
)
from taurus_protect.services.taurus_network.lending_service import (
    CreateLendingOfferRequest,
    CurrencyCollateralRequirement,
    LendingService,
)
from taurus_protect.services.taurus_network.settlement_service import (
    CreateSettlementRequest,
    SettlementAssetTransfer,
    SettlementService,
)
from taurus_protect.services.taurus_network.sharing_service import SharingService
from tests.unit.transport_stub import StubTransport, api_client

ISO = "2024-06-15T12:00:00Z"


def _body(transport: StubTransport) -> Any:
    body = transport.last.body
    return json.loads(body) if isinstance(body, (str, bytes)) else body


def _settlements() -> SettlementService:
    ac = api_client()
    return SettlementService(ac, TaurusNetworkSettlementApi(ac))


def test_settlement_reply_reads_assets_and_per_leg_clip_transactions() -> None:
    transfer = {
        "currencyID": "c-eth",
        "amount": "5",
        "sourceSharedAddressID": "s-1",
        "destinationSharedAddressID": "s-2",
    }
    reply = {
        "result": {
            "id": "st-1",
            "status": "EXECUTING",
            "firstLegAssets": [transfer],
            "clips": [
                {
                    "id": "clip-1",
                    "index": "0",
                    "status": "DONE",
                    "workflowID": "wf-1",
                    "firstLegTransactions": [
                        {
                            "id": "t-1",
                            "assetTransfer": transfer,
                            "requestID": "r-1",
                            "txHash": "0xabc",
                            "txID": "tx-1",
                            "txBlockNumber": "123",
                            "status": "CONFIRMED",
                            "createdAt": ISO,
                        }
                    ],
                    "secondLegTransactions": [{"id": "t-2", "status": "PENDING"}],
                }
            ],
        }
    }
    with StubTransport(reply):
        settlement = _settlements().get_settlement("st-1")

    asset = settlement.first_leg_assets[0]
    assert (
        asset.currency_id,
        asset.amount,
        asset.source_shared_address_id,
        asset.destination_shared_address_id,
    ) == (
        "c-eth",
        "5",
        "s-1",
        "s-2",
    )
    clip = settlement.clips[0]
    assert (clip.id, clip.index, clip.status, clip.workflow_id) == ("clip-1", "0", "DONE", "wf-1")
    tx = clip.first_leg_transactions[0]
    assert (tx.request_id, tx.tx_hash, tx.tx_block_number, tx.status) == (
        "r-1",
        "0xabc",
        "123",
        "CONFIRMED",
    )
    assert tx.asset_transfer.currency_id == "c-eth"
    assert [t.id for t in clip.second_leg_transactions] == ["t-2"]


def test_create_settlement_sends_the_wire_names() -> None:
    req = CreateSettlementRequest(
        target_participant_id="tp",
        first_leg_participant_id="fp",
        first_leg_assets=[
            SettlementAssetTransfer(
                currency_id="c-eth",
                amount="5",
                source_shared_address_id="s-1",
                destination_shared_address_id="s-2",
            )
        ],
        second_leg_assets=[
            SettlementAssetTransfer(currency_id="c-btc", amount="1", source_shared_address_id="s-3")
        ],
    )
    with StubTransport({"settlementID": "st-9"}) as transport:
        assert _settlements().create_settlement(req) == "st-9"

    body = _body(transport)
    assert body["firstLegAssets"] == [
        {
            "currencyID": "c-eth",
            "amount": "5",
            "sourceSharedAddressID": "s-1",
            "destinationSharedAddressID": "s-2",
        }
    ]
    assert body["secondLegAssets"][0]["currencyID"] == "c-btc"
    assert "sharedAddressID" not in json.dumps(body) and '"currency"' not in json.dumps(body)


def test_shared_address_reads_trails_and_internal_address_id() -> None:
    reply = {
        "sharedAddresses": [
            {
                "id": "sa-1",
                "internalAddressID": "42",
                "wladdressID": "7",
                "ownerParticipantId": "p-1",
                "targetParticipantId": "p-2",
                "blockchain": "ETH",
                "network": "mainnet",
                "address": "0xabc",
                "originLabel": "treasury",
                "status": "accepted",
                "pledgesCount": "3",
                "targetAcceptedAt": ISO,
                "trails": [
                    {
                        "id": "tr-1",
                        "sharedAddressID": "sa-1",
                        "addressStatus": "accepted",
                        "comment": "ok",
                        "createdAt": ISO,
                    }
                ],
            }
        ]
    }
    ac = api_client()
    with StubTransport(reply):
        addresses, _ = SharingService(
            ac, TaurusNetworkSharedAddressAssetApi(ac)
        ).list_shared_addresses()

    a = addresses[0]
    assert (a.internal_address_id, a.whitelisted_address_id, a.origin_label, a.pledges_count) == (
        "42",
        "7",
        "treasury",
        "3",
    )
    assert [(t.id, t.address_status, t.comment) for t in a.trails] == [("tr-1", "accepted", "ok")]


def _lending() -> LendingService:
    ac = api_client()
    return LendingService(ac, TaurusNetworkLendingApi(ac))


def test_lending_offer_reads_the_collateral_ratio() -> None:
    reply = {
        "lendingOffer": {
            "id": "o-1",
            "collateralRequirement": {
                "acceptedCurrencies": [
                    {
                        "blockchain": "ETH",
                        "network": "mainnet",
                        "arg1": "",
                        "arg2": "",
                        "ratio": "1.5",
                        "currencyInfo": {"id": "c-eth", "symbol": "ETH"},
                    }
                ]
            },
        }
    }
    with StubTransport(reply):
        offer = _lending().get_lending_offer("o-1")

    c = offer.collateral_requirement.accepted_currencies[0]
    assert (c.ratio, c.blockchain, c.network, c.currency_id) == ("1.5", "ETH", "mainnet", "c-eth")


def test_create_lending_offer_sends_the_ratio() -> None:
    req = CreateLendingOfferRequest(
        currency_id="c-usdc",
        amount="1000",
        annual_percentage_yield="500",
        duration="3M",
        collateral_requirements=[CurrencyCollateralRequirement(currency_id="c-eth", ratio="1.5")],
    )
    with StubTransport({"offerID": "o-2"}) as transport:
        assert _lending().create_lending_offer(req) == "o-2"

    assert _body(transport)["collateralRequirement"] == [{"currencyID": "c-eth", "ratio": "1.5"}]
