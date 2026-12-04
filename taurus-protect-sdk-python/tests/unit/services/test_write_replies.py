"""Write paths read the reply fields validatord actually sends, through the real generated client.

Each of these read a field the generated reply does not have. The five pledge writes required an
``action`` (and mostly a ``result``) the replies never carry, so every SUCCESSFUL write raised a
500, and a caller who retried it wrote a second time. The three creates read ``result`` / ``id``
and returned "" instead of the new id. ``list_providers`` read ``result`` / ``providers`` and
was always empty.
"""

from __future__ import annotations

from taurus_protect._internal.openapi import (
    CurrenciesApi,
    FiatApi,
    TaurusNetworkLendingApi,
    TaurusNetworkPledgeApi,
    TaurusNetworkSettlementApi,
)
from taurus_protect.models.taurus_network.pledge import (
    AddPledgeCollateralRequest,
    AddPledgeCollateralResult,
    CreatePledgeRequest,
    InitiateWithdrawPledgeRequest,
    UnpledgeResult,
    WithdrawPledgeRequest,
    WithdrawPledgeResult,
)
from taurus_protect.services.fiat_service import FiatService
from taurus_protect.services.taurus_network.lending_service import (
    CreateLendingAgreementRequest,
    CreateLendingOfferRequest,
    LendingService,
)
from taurus_protect.services.taurus_network.pledge_service import PledgeService
from taurus_protect.services.taurus_network.settlement_service import (
    CreateSettlementRequest,
    SettlementAssetTransfer,
    SettlementService,
)
from tests.unit.transport_stub import StubTransport, api_client


def _pledges() -> PledgeService:
    ac = api_client()
    return PledgeService(ac, TaurusNetworkPledgeApi(ac))


class TestPledgeWrites:
    def test_create_pledge_returns_the_pledge_and_its_action_id(self) -> None:
        reply = {"result": {"id": "p-1", "status": "CREATED"}, "pledgeActionID": "a-1"}
        req = CreatePledgeRequest(shared_address_id="s-1", currency_id="ETH", amount="10", pledge_type="PLEDGE")
        with StubTransport(reply):
            result = _pledges().create_pledge(req)

        assert result.pledge.id == "p-1"
        assert result.pledge_action_id == "a-1"

    def test_add_collateral_returns_the_action_id(self) -> None:
        with StubTransport({"pledgeActionID": "a-2"}):
            result = _pledges().add_pledge_collateral("p-1", AddPledgeCollateralRequest(amount="5"))
        assert result == AddPledgeCollateralResult(pledge_action_id="a-2")

    def test_withdraw_returns_the_withdrawal_and_action_ids(self) -> None:
        with StubTransport({"pledgeWithdrawalID": "w-1", "pledgeActionID": "a-3"}):
            result = _pledges().withdraw_pledge("p-1", WithdrawPledgeRequest(amount="5"))
        assert result == WithdrawPledgeResult(pledge_withdrawal_id="w-1", pledge_action_id="a-3")

    def test_initiate_withdraw_returns_the_withdrawal_and_action_ids(self) -> None:
        with StubTransport({"pledgeWithdrawalID": "w-2", "pledgeActionID": "a-4"}):
            result = _pledges().initiate_withdraw_pledge("p-1", InitiateWithdrawPledgeRequest(amount="5"))
        assert result == WithdrawPledgeResult(pledge_withdrawal_id="w-2", pledge_action_id="a-4")

    def test_unpledge_returns_the_action_id(self) -> None:
        # It also never reached the wire: the generated call requires a body it was not given.
        with StubTransport({"pledgeActionID": "a-5"}) as transport:
            result = _pledges().unpledge("p-1")
        assert result == UnpledgeResult(pledge_action_id="a-5")
        assert transport.last.path.endswith("/p-1/unpledge")


class TestCreatesReturnTheNewId:
    def test_create_lending_agreement(self) -> None:
        ac = api_client()
        with StubTransport({"lendingAgreementID": "la-1"}):
            new_id = LendingService(ac, TaurusNetworkLendingApi(ac)).create_lending_agreement(
                CreateLendingAgreementRequest(borrower_shared_address_id="s-1", lending_offer_id="o-1")
            )
        assert new_id == "la-1"

    def test_create_lending_offer(self) -> None:
        ac = api_client()
        with StubTransport({"offerID": "o-1"}):
            new_id = LendingService(ac, TaurusNetworkLendingApi(ac)).create_lending_offer(
                CreateLendingOfferRequest(currency_id="ETH", amount="10", annual_percentage_yield="500", duration="3M")
            )
        assert new_id == "o-1"

    def test_create_settlement(self) -> None:
        ac = api_client()
        with StubTransport({"settlementID": "st-1"}):
            new_id = SettlementService(ac, TaurusNetworkSettlementApi(ac)).create_settlement(
                CreateSettlementRequest(
                    target_participant_id="tp",
                    first_leg_participant_id="fp",
                    first_leg_assets=[SettlementAssetTransfer(currency_id="c-eth", amount="1", source_shared_address_id="s-1")],
                    second_leg_assets=[SettlementAssetTransfer(currency_id="c-btc", amount="1", source_shared_address_id="s-2")],
                )
            )
        assert new_id == "st-1"


def test_list_providers_reads_fiat_providers() -> None:
    ac = api_client()
    with StubTransport({"fiatProviders": [{"provider": "bank-a"}, {"provider": "bank-b"}]}):
        providers = FiatService(ac, FiatApi(ac), CurrenciesApi(ac)).list_providers()
    assert [p.provider for p in providers] == ["bank-a", "bank-b"]
