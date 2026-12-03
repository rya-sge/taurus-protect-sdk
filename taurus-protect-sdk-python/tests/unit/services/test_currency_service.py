"""Unit tests for CurrencyService."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from taurus_protect.errors import NotFoundError
from taurus_protect.services.currency_service import CurrencyService


class TestList:
    """Tests for CurrencyService.list()."""

    def _make_service(self) -> tuple:
        api_client = MagicMock()
        currencies_api = MagicMock()
        service = CurrencyService(api_client=api_client, currencies_api=currencies_api)
        return service, currencies_api

    def test_list_returns_currencies(self) -> None:
        service, api = self._make_service()

        reply = MagicMock()
        reply.result = [MagicMock(), MagicMock()]
        reply.currencies = None
        api.wallet_service_get_currencies.return_value = reply

        with patch(
            "taurus_protect.services.currency_service.currencies_from_dto",
            return_value=[MagicMock(), MagicMock()],
        ):
            result = service.list()

        assert len(result) == 2

    def test_list_returns_empty_when_no_result(self) -> None:
        service, api = self._make_service()

        reply = MagicMock()
        reply.result = None
        reply.currencies = None
        api.wallet_service_get_currencies.return_value = reply

        result = service.list()
        assert result == []

    def test_list_passes_show_disabled(self) -> None:
        service, api = self._make_service()

        reply = MagicMock()
        reply.result = None
        reply.currencies = None
        api.wallet_service_get_currencies.return_value = reply

        service.list(show_disabled=True)

        api.wallet_service_get_currencies.assert_called_once_with(
            show_disabled=True,
            include_logo=None,
        )


class TestGet:
    """Tests for CurrencyService.get()."""

    def _make_service(self) -> tuple:
        api_client = MagicMock()
        currencies_api = MagicMock()
        service = CurrencyService(api_client=api_client, currencies_api=currencies_api)
        return service, currencies_api

    def test_get_raises_for_empty_id(self) -> None:
        service, _ = self._make_service()

        with pytest.raises(ValueError, match="currency_id"):
            service.get("")

    def test_get_raises_not_found(self) -> None:
        service, api = self._make_service()

        reply = MagicMock()
        reply.result = None
        reply.currencies = None
        api.wallet_service_get_currencies.return_value = reply

        with patch(
            "taurus_protect.services.currency_service.currencies_from_dto",
            return_value=[],
        ):
            # list() returns empty, so get() won't find the currency
            with pytest.raises(NotFoundError, match="not found"):
                service.get("nonexistent")

    def test_get_returns_matching_currency(self) -> None:
        service, api = self._make_service()

        mock_currency = MagicMock()
        mock_currency.id = "ETH"

        reply = MagicMock()
        reply.result = [MagicMock()]
        reply.currencies = None
        api.wallet_service_get_currencies.return_value = reply

        with patch(
            "taurus_protect.services.currency_service.currencies_from_dto",
            return_value=[mock_currency],
        ):
            result = service.get("ETH")

        assert result is mock_currency


class TestGetByBlockchain:
    """Tests for CurrencyService.get_by_blockchain()."""

    def _make_service(self) -> tuple:
        api_client = MagicMock()
        currencies_api = MagicMock()
        service = CurrencyService(api_client=api_client, currencies_api=currencies_api)
        return service, currencies_api

    def test_get_by_blockchain_raises_for_empty_blockchain(self) -> None:
        service, _ = self._make_service()

        with pytest.raises(ValueError, match="blockchain"):
            service.get_by_blockchain("", "mainnet")

    def test_get_by_blockchain_raises_for_empty_network(self) -> None:
        service, _ = self._make_service()

        with pytest.raises(ValueError, match="network"):
            service.get_by_blockchain("ETH", "")

    def test_get_by_blockchain_returns_currency(self) -> None:
        service, api = self._make_service()

        mock_currency = MagicMock()
        reply = MagicMock()
        reply.result = MagicMock()
        api.wallet_service_get_currency.return_value = reply

        with patch(
            "taurus_protect.services.currency_service.currency_from_dto",
            return_value=mock_currency,
        ):
            result = service.get_by_blockchain("ETH", "mainnet")

        assert result is mock_currency

    def test_get_by_blockchain_raises_not_found(self) -> None:
        service, api = self._make_service()

        reply = MagicMock()
        reply.result = None
        api.wallet_service_get_currency.return_value = reply

        with patch(
            "taurus_protect.services.currency_service.currency_from_dto",
            return_value=None,
        ):
            with pytest.raises(NotFoundError, match="not found"):
                service.get_by_blockchain("ETH", "mainnet")


class TestGetBaseCurrency:
    """CurrencyService.get_base_currency(), from generated replies.

    The reply's ``result`` names the base currency (a string). Until 1.1.0 it was mapped as if it
    were a currency, so this returned an empty ``Currency`` for every real reply; the old test
    patched the mapper and never saw it.
    """

    CURRENCIES = {"result": [
        {"id": "cid-eth", "symbol": "ETH", "name": "Ethereum"},
        {"id": "cid-chf", "symbol": "CHF", "name": "Swiss franc"},
    ]}

    def _service(self, base):
        from taurus_protect._internal.openapi.api.currencies_api import CurrenciesApi
        from taurus_protect._internal.openapi.models.tgvalidatord_get_base_currency_reply import (
            TgvalidatordGetBaseCurrencyReply,
        )
        from taurus_protect._internal.openapi.models.tgvalidatord_get_currencies_reply import (
            TgvalidatordGetCurrenciesReply,
        )

        api = MagicMock(spec=CurrenciesApi)
        api.wallet_service_get_base_currency.return_value = TgvalidatordGetBaseCurrencyReply.from_dict(
            {} if base is None else {"result": base}
        )
        api.wallet_service_get_currencies.return_value = TgvalidatordGetCurrenciesReply.from_dict(self.CURRENCIES)
        return CurrencyService(api_client=MagicMock(), currencies_api=api)

    @pytest.mark.parametrize("base", ["CHF", "cid-chf"], ids=["by-symbol", "by-id"])
    def test_returns_the_named_currency(self, base: str) -> None:
        c = self._service(base).get_base_currency()
        assert (c.id, c.symbol, c.name) == ("cid-chf", "CHF", "Swiss franc")

    def test_raises_not_found_when_none_is_configured(self) -> None:
        with pytest.raises(NotFoundError, match="Base currency not configured"):
            self._service(None).get_base_currency()

    def test_raises_not_found_when_the_named_currency_is_unknown(self) -> None:
        with pytest.raises(NotFoundError, match="'XYZ'"):
            self._service("XYZ").get_base_currency()
