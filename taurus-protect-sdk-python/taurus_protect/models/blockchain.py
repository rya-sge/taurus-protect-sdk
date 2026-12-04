"""Blockchain-related models for Taurus-PROTECT SDK."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from taurus_protect.models.currency import Currency


class Asset(BaseModel):
    """
    A cryptocurrency or token asset.

    Attributes:
        id: Unique asset identifier.
        name: Human-readable asset name.
        symbol: Asset symbol (e.g., "BTC", "ETH").
        blockchain: Blockchain name.
        network: Network name (e.g., "mainnet", "testnet").
        decimals: Number of decimal places.
        logo_url: URL to the asset logo.
        enabled: Whether the asset is enabled.
        is_token: Whether this is a token on another blockchain.
        contract_address: Token contract address (if token).
    """

    id: str = Field(description="Unique asset identifier")
    name: Optional[str] = Field(default=None, description="Asset name")
    symbol: Optional[str] = Field(default=None, description="Asset symbol")
    blockchain: Optional[str] = Field(default=None, description="Blockchain name")
    network: Optional[str] = Field(default=None, description="Network name")
    decimals: int = Field(default=0, description="Decimal places")
    logo_url: Optional[str] = Field(default=None, description="Logo URL")
    enabled: bool = Field(default=True, description="Whether enabled")
    is_token: bool = Field(default=False, description="Whether this is a token")
    contract_address: Optional[str] = Field(default=None, description="Token contract address")

    model_config = {"frozen": True}


class EVMBlockchainInfo(BaseModel):
    """EVM-specific blockchain information."""

    chain_id: Optional[str] = None

    model_config = {"frozen": True}


class DOTBlockchainInfo(BaseModel):
    """Polkadot-specific blockchain information."""

    current_era: Optional[str] = None
    max_nominations: Optional[str] = None
    fork_number: Optional[str] = None
    fork_migrated_at: Optional[datetime] = None

    model_config = {"frozen": True}


class XTZBlockchainInfo(BaseModel):
    """Tezos-specific blockchain information."""

    current_cycle: Optional[str] = None

    model_config = {"frozen": True}


class Blockchain(BaseModel):
    """
    A blockchain network, as the blockchains endpoint returns it. Same shape as the Go
    ``Blockchain``.

    ``id`` is ``"<symbol>_<network>"`` (``"ETH_mainnet"``), built by the SDK for ``get_by_id``.
    Until 1.1.0 ``name`` held the symbol when the reply had one, and ``display_name``,
    ``enabled``, ``native_currency``, ``block_time`` and ``confirmations_required`` were read
    from fields the endpoint does not return.
    """

    id: str = Field(description='"<symbol>_<network>", for get_by_id')
    symbol: str = Field(default="", description='Blockchain symbol, e.g. "ETH"')
    name: Optional[str] = Field(default=None, description='Blockchain name, e.g. "Ethereum"')
    network: str = Field(default="", description="Network name")
    chain_id: Optional[str] = Field(default=None, description="Chain ID")
    blackhole_address: Optional[str] = None
    confirmations: Optional[str] = Field(default=None, description="Confirmations required")
    block_height: Optional[str] = Field(default=None, description="Current block height, when requested")
    is_layer2_chain: Optional[bool] = None
    layer1_network: Optional[str] = None
    base_currency: Optional[Currency] = None
    evm_info: Optional[EVMBlockchainInfo] = None
    dot_info: Optional[DOTBlockchainInfo] = None
    xtz_info: Optional[XTZBlockchainInfo] = None

    model_config = {"frozen": True}


class Exchange(BaseModel):
    """
    An exchange account, as the exchanges endpoint returns it. Same shape as the Go ``Exchange``.

    Until 1.1.0 this had ``name``, ``exchange_label``, ``currency_id``, ``balance``,
    ``pending_balance`` and ``enabled``, none of which the endpoint returns.
    """

    id: str = Field(description="Exchange account ID")
    exchange: Optional[str] = Field(default=None, description='Exchange, e.g. "kraken"')
    account: Optional[str] = None
    currency: Optional[str] = Field(default=None, description="Currency symbol")
    type: Optional[str] = None
    total_balance: Optional[str] = None
    status: Optional[str] = None
    container: Optional[str] = None
    label: Optional[str] = None
    display_label: Optional[str] = None
    has_wla: Optional[bool] = Field(default=None, description="Has a whitelisted address")
    base_currency_valuation: Optional[str] = None
    currency_info: Optional[Currency] = None
    creation_date: Optional[datetime] = None
    update_date: Optional[datetime] = None

    model_config = {"frozen": True}


class FiatCurrency(BaseModel):
    """
    A fiat currency.

    Attributes:
        id: Currency identifier.
        code: Currency code (e.g., "USD", "EUR", "CHF").
        name: Human-readable currency name.
        symbol: Currency symbol (e.g., "$", "EUR").
        decimals: Number of decimal places.
        enabled: Whether the currency is enabled.
    """

    id: str = Field(description="Currency identifier")
    code: str = Field(description="Currency code")
    name: Optional[str] = Field(default=None, description="Currency name")
    symbol: Optional[str] = Field(default=None, description="Currency symbol")
    decimals: int = Field(default=2, description="Decimal places")
    enabled: bool = Field(default=True, description="Whether enabled")

    model_config = {"frozen": True}


class FiatProviderAccount(BaseModel):
    """
    A fiat provider account.

    Attributes:
        id: Unique account identifier.
        name: Account name.
        provider: Provider name.
        label: Provider label.
        account_type: Account type.
        account_identifier: The provider's identifier for the account.
        currency_id: Currency identifier.
        currency_code: Currency symbol.
        balance: Total balance.
        base_currency_valuation: Balance valued in the tenant's base currency.
        created_at: When the account was created.
        updated_at: When the account was last updated.
        enabled: Whether the account is enabled.
    """

    id: str = Field(description="Unique account identifier")
    name: Optional[str] = Field(default=None, description="Account name")
    provider: Optional[str] = Field(default=None, description="Provider name")
    label: Optional[str] = Field(default=None, description="Provider label")
    account_type: Optional[str] = Field(default=None, description="Account type")
    account_identifier: Optional[str] = Field(default=None, description="Provider identifier")
    currency_id: Optional[str] = Field(default=None, description="Currency ID")
    currency_code: Optional[str] = Field(default=None, description="Currency symbol")
    balance: Optional[str] = Field(default=None, description="Total balance")
    base_currency_valuation: Optional[str] = Field(
        default=None, description="Balance in the base currency"
    )
    created_at: Optional[datetime] = Field(default=None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(default=None, description="Last update timestamp")
    enabled: bool = Field(default=True, description="Whether enabled")

    model_config = {"frozen": True}


class FiatProviderEntity(BaseModel):
    """
    An entity registered with a fiat provider.

    Attributes:
        id: Unique entity identifier.
        provider: Provider name.
        label: Provider label.
        account_identifier: The provider's identifier for the entity.
        name: Entity name.
        details: Provider-specific details.
        created_at: When the entity was created.
        updated_at: When the entity was last updated.
    """

    id: str = Field(description="Unique entity identifier")
    provider: Optional[str] = Field(default=None, description="Provider name")
    label: Optional[str] = Field(default=None, description="Provider label")
    account_identifier: Optional[str] = Field(default=None, description="Provider identifier")
    name: Optional[str] = Field(default=None, description="Entity name")
    details: Optional[str] = Field(default=None, description="Provider-specific details")
    created_at: Optional[datetime] = Field(default=None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(default=None, description="Last update timestamp")

    model_config = {"frozen": True}


class ExchangeRate(BaseModel):
    """
    An exchange rate between two currencies.

    Attributes:
        from_currency: Source currency code.
        to_currency: Target currency code.
        rate: Exchange rate.
        timestamp: When the rate was fetched.
    """

    from_currency: str = Field(description="Source currency code")
    to_currency: str = Field(description="Target currency code")
    rate: str = Field(description="Exchange rate")
    timestamp: Optional[datetime] = Field(default=None, description="Rate timestamp")

    model_config = {"frozen": True}
