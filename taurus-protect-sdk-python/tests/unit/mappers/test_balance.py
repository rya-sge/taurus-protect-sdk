"""Unit tests for balance-related mapper functions."""

from types import SimpleNamespace

import pytest

from taurus_protect.mappers.currency import (
    asset_balance_from_dto as currency_asset_balance_from_dto,
    asset_balances_from_dto,
)
from taurus_protect.mappers.wallet import (
    asset_balance_from_dto as wallet_asset_balance_from_dto,
    balance_from_dto,
    balance_history_point_from_dto,
)


class TestBalanceFromDto:
    """Tests for balance_from_dto function (wallet module)."""

    def test_maps_all_fields(self) -> None:
        dto = SimpleNamespace(
            total_confirmed="1000000",
            total_unconfirmed="500000",
            available_confirmed="800000",
            available_unconfirmed="300000",
            reserved_confirmed="200000",
            reserved_unconfirmed="200000",
        )
        result = balance_from_dto(dto)
        assert result is not None
        assert result.total_confirmed == "1000000"
        assert result.total_unconfirmed == "500000"
        assert result.available_confirmed == "800000"
        assert result.available_unconfirmed == "300000"
        assert result.reserved_confirmed == "200000"
        assert result.reserved_unconfirmed == "200000"

    def test_returns_none_for_none(self) -> None:
        assert balance_from_dto(None) is None


class TestBalanceHistoryPointFromDto:
    """From wire JSON: the time is ``pointDate`` and the amounts are nested under ``balance``.

    Until 1.1.0 all five fields were read from the top level of the point, so they were empty.
    """

    def test_maps_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_balance_history_point import (
            TgvalidatordBalanceHistoryPoint,
        )

        dto = TgvalidatordBalanceHistoryPoint.from_dict({
            "pointDate": "2024-06-15T12:00:00Z",
            "balance": {"totalConfirmed": "100", "totalUnconfirmed": "110",
                        "availableConfirmed": "90", "availableUnconfirmed": "95"},
        })
        p = balance_history_point_from_dto(dto)
        assert p.timestamp is not None and p.timestamp.year == 2024
        assert (p.total_confirmed, p.total_unconfirmed, p.available_confirmed, p.available_unconfirmed) == (
            "100", "110", "90", "95")

    def test_a_point_without_a_balance(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_balance_history_point import (
            TgvalidatordBalanceHistoryPoint,
        )

        p = balance_history_point_from_dto(TgvalidatordBalanceHistoryPoint.from_dict({}))
        assert p.timestamp is None and p.total_confirmed == "0"

    def test_returns_none_for_none(self) -> None:
        assert balance_history_point_from_dto(None) is None


class TestCurrencyAssetBalanceFromDto:
    """From wire JSON. Until 1.1.0 ``currency_id`` held the currency name; wallet_id/address_id are gone."""

    def test_maps_nested_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_asset_balance import TgvalidatordAssetBalance

        dto = TgvalidatordAssetBalance.from_dict({
            "asset": {"currency": "ETH", "currencyInfo": {"id": "cid-eth", "blockchain": "ETH", "network": "mainnet"}},
            "balance": {"totalConfirmed": "1000", "totalUnconfirmed": "1200"},
        })
        b = currency_asset_balance_from_dto(dto)
        assert (b.currency_id, b.currency, b.blockchain, b.network) == ("cid-eth", "ETH", "ETH", "mainnet")
        assert (b.balance, b.pending_balance) == ("1000", "1200")

    def test_returns_none_for_none(self) -> None:
        assert currency_asset_balance_from_dto(None) is None


class TestAssetBalancesFromDto:
    """Tests for asset_balances_from_dto function."""

    def test_returns_empty_for_none(self) -> None:
        assert asset_balances_from_dto(None) == []

    def test_returns_empty_for_empty_list(self) -> None:
        assert asset_balances_from_dto([]) == []


class TestWalletAssetBalanceFromDto:
    """Tests for asset_balance_from_dto function (wallet module)."""

    def test_maps_nested_fields(self) -> None:
        dto = SimpleNamespace(
            asset=SimpleNamespace(
                id="a1", symbol="ETH", name="Ethereum",
                decimals=18, blockchain="ETH",
            ),
            balance=SimpleNamespace(
                total_confirmed="1000",
                total_unconfirmed="500",
                available_confirmed="800",
                available_unconfirmed="400",
                reserved_confirmed="200",
                reserved_unconfirmed="100",
            ),
        )
        result = wallet_asset_balance_from_dto(dto)
        assert result is not None
        assert result.asset is not None
        assert result.balance is not None
        assert result.balance.total_confirmed == "1000"

    def test_returns_none_for_none(self) -> None:
        assert wallet_asset_balance_from_dto(None) is None
