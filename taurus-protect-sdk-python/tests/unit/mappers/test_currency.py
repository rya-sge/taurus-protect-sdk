"""Unit tests for currency mapper."""

from types import SimpleNamespace

import pytest

from taurus_protect.mappers.currency import (
    asset_balance_from_dto,
    asset_balances_from_dto,
    currencies_from_dto,
    currency_from_dto,
    nft_collection_balance_from_dto,
    nft_collection_balances_from_dto,
)


class TestCurrencyFromDto:
    """Tests for currency_from_dto function."""

    def test_maps_all_fields(self) -> None:
        dto = SimpleNamespace(
            id="BTC",
            name="Bitcoin",
            symbol="BTC",
            blockchain="BTC",
            network="mainnet",
            decimals=8,
            logo_url="https://example.com/btc.png",
            logo=None,
            enabled=True,
            is_token=False,
            contract_address=None,
            token_contract_address=None,
            display_name="Bitcoin (BTC)",
            type="NATIVE",
            coin_type_index="0",
            token_id="",
            wlca_id=None,
            is_erc20=False,
            is_fa12=False,
            is_fa20=False,
            is_nft=False,
            is_utxo_based=True,
            is_account_based=False,
            is_fiat=False,
            has_staking=False,
        )
        result = currency_from_dto(dto)
        assert result is not None
        assert result.id == "BTC"
        assert result.name == "Bitcoin"
        assert result.symbol == "BTC"
        assert result.decimals == 8
        assert result.is_utxo_based is True
        assert result.is_token is False
        assert result.enabled is True

    def test_returns_none_for_none(self) -> None:
        assert currency_from_dto(None) is None

    def test_handles_logo_fallback(self) -> None:
        dto = SimpleNamespace(
            id="ETH",
            name="Ethereum",
            symbol="ETH",
            blockchain="ETH",
            network="mainnet",
            decimals=18,
            logo_url=None,
            logo="https://example.com/eth.png",
            enabled=None,
            is_token=None,
            contract_address=None,
            token_contract_address=None,
            display_name=None,
            type=None,
            coin_type_index=None,
            token_id=None,
            wlca_id=None,
            is_erc20=None,
            is_fa12=None,
            is_fa20=None,
            is_nft=None,
            is_utxo_based=None,
            is_account_based=None,
            is_fiat=None,
            has_staking=None,
        )
        result = currency_from_dto(dto)
        assert result is not None
        assert result.logo_url == "https://example.com/eth.png"
        # enabled defaults to True when None
        assert result.enabled is True

    def test_reads_contract_address_and_logo_from_the_wire(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_currency import (
            TgvalidatordCurrency,
        )

        dto = TgvalidatordCurrency.from_dict(
            {
                "id": "USDT",
                "symbol": "USDT",
                "contractAddress": "0xdac17f",
                "logo": "https://x/usdt.png",
            }
        )
        result = currency_from_dto(dto)
        assert (result.contract_address, result.logo_url) == ("0xdac17f", "https://x/usdt.png")


class TestCurrenciesFromDto:
    """Tests for currencies_from_dto function."""

    def test_maps_list(self) -> None:
        dtos = [
            SimpleNamespace(
                id="BTC",
                name="Bitcoin",
                symbol="BTC",
                blockchain="BTC",
                network=None,
                decimals=8,
                logo_url=None,
                logo=None,
                enabled=True,
                is_token=False,
                contract_address=None,
                token_contract_address=None,
                display_name=None,
                type=None,
                coin_type_index=None,
                token_id=None,
                wlca_id=None,
                is_erc20=None,
                is_fa12=None,
                is_fa20=None,
                is_nft=None,
                is_utxo_based=None,
                is_account_based=None,
                is_fiat=None,
                has_staking=None,
            ),
        ]
        result = currencies_from_dto(dtos)
        assert len(result) == 1

    def test_returns_empty_for_none(self) -> None:
        assert currencies_from_dto(None) == []


class TestAssetBalanceFromDto:
    """From wire JSON. Until 1.1.0 ``currency_id`` held the currency name; wallet_id/address_id are gone."""

    def test_maps_nested_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_asset_balance import TgvalidatordAssetBalance

        dto = TgvalidatordAssetBalance.from_dict({
            "asset": {"currency": "ETH", "currencyInfo": {"id": "cid-eth", "blockchain": "ETH", "network": "mainnet"}},
            "balance": {"totalConfirmed": "1000", "totalUnconfirmed": "1200"},
        })
        b = asset_balance_from_dto(dto)
        assert (b.currency_id, b.currency, b.blockchain, b.network) == ("cid-eth", "ETH", "ETH", "mainnet")
        assert (b.balance, b.pending_balance) == ("1000", "1200")

    def test_returns_none_for_none(self) -> None:
        assert asset_balance_from_dto(None) is None


class TestAssetBalancesFromDto:
    """Tests for asset_balances_from_dto function."""

    def test_returns_empty_for_none(self) -> None:
        assert asset_balances_from_dto(None) == []


class TestNftCollectionBalanceFromDto:
    """From wire JSON: the collection is ``currencyInfo``, the count its confirmed ``balance``.

    Until 1.1.0 every field was read from names the API does not send.
    """

    def test_maps_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_nft_collection_balance import (
            TgvalidatordNFTCollectionBalance,
        )

        dto = TgvalidatordNFTCollectionBalance.from_dict({
            "currencyInfo": {"name": "Bored Apes", "contractAddress": "0xbc4c", "blockchain": "ETH", "network": "mainnet"},
            "balance": {"totalConfirmed": "3"},
        })
        n = nft_collection_balance_from_dto(dto)
        assert (n.collection_name, n.contract_address, n.blockchain, n.network, n.count) == (
            "Bored Apes", "0xbc4c", "ETH", "mainnet", 3)

    def test_a_collection_without_a_balance_counts_zero(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_nft_collection_balance import (
            TgvalidatordNFTCollectionBalance,
        )

        assert nft_collection_balance_from_dto(TgvalidatordNFTCollectionBalance.from_dict({})).count == 0

    def test_returns_none_for_none(self) -> None:
        assert nft_collection_balance_from_dto(None) is None


class TestNftCollectionBalancesFromDto:
    """Tests for nft_collection_balances_from_dto function."""

    def test_returns_empty_for_none(self) -> None:
        assert nft_collection_balances_from_dto(None) == []
