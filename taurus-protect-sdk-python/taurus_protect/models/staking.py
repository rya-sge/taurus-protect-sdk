"""Staking and fee models for Taurus-PROTECT SDK."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from taurus_protect.models.currency import Currency


class ETHValidatorInfo(BaseModel):
    """
    An ETH validator, as the ETH validators endpoint returns it. Same shape as the Go, Java and
    TypeScript ``ETHValidatorInfo``.

    Until 1.1.0 this was ``Validator`` with ``name``, ``address``, ``commission``, ``total_stake``
    and ``active``, none of which the endpoint returns.
    """

    id: Optional[str] = Field(default=None, description="Validator ID")
    pubkey: Optional[str] = Field(default=None, description="Validator public key")
    status: Optional[str] = Field(default=None, description="Validator status")
    balance: Optional[str] = Field(default=None, description="Balance, in the smallest unit")
    network: Optional[str] = Field(default=None, description="Network")
    provider: Optional[str] = Field(default=None, description="Staking provider")
    address_id: Optional[str] = Field(default=None, description="Taurus-PROTECT address ID")

    model_config = {"frozen": True}


class SolanaStakeAccount(BaseModel):
    """The Solana part of a stake account."""

    derivation_index: Optional[str] = None
    state: Optional[str] = None
    validator_address: Optional[str] = None
    active_balance: Optional[str] = None
    inactive_balance: Optional[str] = None
    allow_merge: Optional[bool] = None

    model_config = {"frozen": True}


class StakeAccount(BaseModel):
    """
    A stake account, as the stake-accounts endpoint returns it. Same shape as the Go, Java and
    TypeScript ``StakeAccount``.

    Until 1.1.0 this was ``StakingInfo`` with ``validator_id``, ``staked_amount``, ``rewards``,
    ``staked_at`` and ``unbonding_at``, none of which the endpoint returns.
    """

    id: Optional[str] = None
    address_id: Optional[str] = None
    account_address: Optional[str] = None
    account_type: Optional[str] = Field(default=None, description="Raw wire value; kept when unknown")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    updated_at_block: Optional[str] = None
    solana_stake_account: Optional[SolanaStakeAccount] = None

    model_config = {"frozen": True}


class Fee(BaseModel):
    """
    The current network fee for one currency, as the fees endpoint returns it. Same shape as the
    Go ``FeeV2``, Java ``Fee`` and TypeScript ``FeeV2``.

    Until 1.1.0 this was ``FeeEstimate`` with low/medium/high tiers and gas fields; the endpoint
    returns none of them (one value per currency), so every estimate was empty.
    """

    currency_id: Optional[str] = Field(default=None, description="Currency ID")
    value: Optional[str] = Field(default=None, description="Fee, in the smallest unit of denom")
    denom: Optional[str] = Field(default=None, description="Unit of value")
    currency_info: Optional[Currency] = Field(default=None, description="The currency")
    update_date: Optional[datetime] = Field(default=None, description="When the fee was last updated")

    model_config = {"frozen": True}


class FeePayerEthLocal(BaseModel):
    """A local ETH fee payer: a Taurus-PROTECT address pays the fees."""

    address_id: Optional[str] = None
    forwarder_address_id: Optional[str] = None
    auto_approve: Optional[bool] = None
    creator_address_id: Optional[str] = None
    forwarder_kind: Optional[str] = Field(default=None, description="Raw wire value; kept when unknown")

    model_config = {"frozen": True}


class FeePayerEthRemote(BaseModel):
    """A remote ETH fee payer. The wire's password and private key are deliberately not mapped."""

    url: Optional[str] = None
    username: Optional[str] = None
    from_address_id: Optional[str] = None
    forwarder_address: Optional[str] = None
    forwarder_address_id: Optional[str] = None
    creator_address: Optional[str] = None
    creator_address_id: Optional[str] = None
    forwarder_kind: Optional[str] = Field(default=None, description="Raw wire value; kept when unknown")

    model_config = {"frozen": True}


class FeePayerEth(BaseModel):
    """ETH fee payer configuration: ``kind`` says whether ``local`` or ``remote`` applies."""

    kind: Optional[str] = None
    local: Optional[FeePayerEthLocal] = None
    remote: Optional[FeePayerEthRemote] = None

    model_config = {"frozen": True}


class FeePayerInfo(BaseModel):
    """The fee payer configuration itself (the wire's nested ``feePayer``)."""

    blockchain: Optional[str] = None
    eth: Optional[FeePayerEth] = None

    model_config = {"frozen": True}


class FeePayer(BaseModel):
    """
    Fee payer account.

    A fee payer is an account used to pay transaction fees on behalf of other accounts.
    This is commonly used for gas station networks or meta-transactions. Same shape as the
    Go, Java and TypeScript ``FeePayer``.

    Attributes:
        id: Unique fee payer identifier.
        tenant_id: Tenant the fee payer belongs to.
        blockchain: Blockchain type.
        network: Network identifier.
        name: Fee payer name.
        created_at: When the fee payer was created (the wire's ``creationDate``).
        fee_payer_info: The fee payer configuration.

    Until 1.1.0 this model had ``address``, ``balance``, ``status`` and ``updated_at``. The wire
    has none of them, so they were always empty, and ``status`` always read ``"active"``.
    """

    id: str = Field(description="Unique fee payer identifier")
    tenant_id: Optional[str] = Field(default=None, description="Tenant identifier")
    blockchain: str = Field(default="", description="Blockchain type")
    network: str = Field(default="", description="Network identifier")
    name: Optional[str] = Field(default=None, description="Fee payer name")
    created_at: Optional[datetime] = Field(default=None, description="Creation timestamp")
    fee_payer_info: Optional[FeePayerInfo] = Field(default=None, description="Fee payer configuration")

    model_config = {"frozen": True}


class UnsignedPayload(BaseModel):
    """
    Unsigned transaction payload for air-gap signing.

    Used in air-gap (cold storage) signing workflows where the transaction
    is prepared online but signed offline.

    Attributes:
        request_id: The request ID this payload belongs to.
        payload: The raw unsigned payload bytes as hex.
        hash: Hash of the payload to be signed.
        blockchain: Blockchain type.
        network: Network identifier.
    """

    request_id: str = Field(description="Request ID this payload belongs to")
    payload: str = Field(description="Raw unsigned payload as hex")
    hash: str = Field(default="", description="Hash of payload to be signed")
    blockchain: str = Field(default="", description="Blockchain type")
    network: str = Field(default="", description="Network identifier")

    model_config = {"frozen": True}
