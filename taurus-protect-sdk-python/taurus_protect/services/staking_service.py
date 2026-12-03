"""Staking service for Taurus-PROTECT SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_eth_validator_info import (
    TgvalidatordETHValidatorInfo,
)
from taurus_protect._internal.openapi.models.tgvalidatord_stake_account import (
    TgvalidatordStakeAccount,
)
from taurus_protect.models.pagination import cursor_request
from taurus_protect.models.staking import ETHValidatorInfo, SolanaStakeAccount, StakeAccount
from taurus_protect.services._base import BaseService

if TYPE_CHECKING:
    from taurus_protect._internal.openapi.api.staking_api import StakingApi


class StakingService(BaseService):
    """
    Service for staking operations.

    Provides methods to list validators and get staking information
    for addresses across supported blockchains.

    Supported blockchains include:
    - Ethereum (ETH) - Validator info
    - Solana (SOL) - Stake accounts
    - Cardano (ADA) - Stake pool info
    - Near (NEAR) - Validator info
    - Fantom (FTM) - Validator info
    - Internet Computer (ICP) - Neuron info
    - Tezos (XTZ) - Staking rewards

    Example:
        >>> # List ETH validators
        >>> validators = client.staking.list_validators(blockchain="ETH")
        >>> for v in validators:
        ...     print(f"{v.name}: {v.commission}% commission")
        >>>
        >>> # Get staking info for an address
        >>> info = client.staking.get_staking_info(address_id=123)
        >>> print(f"Staked: {info.staked_amount}")
    """

    def __init__(self, api_client: Any, staking_api: "StakingApi") -> None:
        """
        Initialize staking service.

        Args:
            api_client: The OpenAPI client instance.
            staking_api: The StakingApi service from OpenAPI client.
        """
        super().__init__(api_client)
        self._api = staking_api

    def list_validators(
        self,
        blockchain: str,
        network: str = "mainnet",
        *,
        ids: Optional[List[str]] = None,
    ) -> List[ETHValidatorInfo]:
        """
        List validators for a blockchain: every validator the endpoint returns.

        Only ETH has a validators list, and it does not page; every other chain returns
        an empty list.

        Args:
            blockchain: Blockchain type (e.g., "ETH").
            network: Network identifier (default: "mainnet").
            ids: Keep only these ETH validator IDs.

        Returns:
            Every matching validator.

        Raises:
            ValueError: If blockchain is empty.
            APIError: If the API request fails.

        Example:
            >>> validators = client.staking.list_validators(blockchain="ETH", network="mainnet")
            >>> print(f"Found {len(validators)} validators")
        """
        self._validate_required(blockchain, "blockchain")

        blockchain_upper = blockchain.upper()
        if blockchain_upper != "ETH":
            # ADA, NEAR, FTM and ICP are looked up one pool, validator or neuron at a
            # time, and SOL has stake accounts; none has a list of validators.
            return []

        try:
            resp = self._api.staking_service_get_eth_validators_info(
                network=network, ids=ids or None
            )
            return self._map_eth_validators(resp, blockchain_upper, network)
        except Exception as e:
            raise self._handle_error(e) from e

    def _map_eth_validators(self, resp: Any, blockchain: str, network: str) -> List[ETHValidatorInfo]:
        """Map the ETH validators reply, reading only the fields its rows have."""
        return [v for dto in resp.validators or [] if (v := _eth_validator_from_dto(dto)) is not None]

    def get_staking_info(self, address_id: int) -> Optional[StakeAccount]:
        """
        Get the stake account of an address (Solana).

        Args:
            address_id: The address ID.

        Returns:
            The address's stake account, or None when it has none.

        Raises:
            ValueError: If address_id is invalid.
            APIError: If the API request fails.

        Until 1.1.0 this returned ``StakingInfo`` with ``staked_amount``, ``rewards`` and
        ``staked_at``, which the endpoint does not return, so they were always empty.

        Example:
            >>> account = client.staking.get_staking_info(address_id=123)
            >>> if account and account.solana_stake_account:
            ...     print(account.solana_stake_account.active_balance)
        """
        if address_id <= 0:
            raise ValueError("address_id must be positive")

        try:
            # Stake accounts (SOL); only the first one is read, so ask for one.
            resp = self._api.staking_service_get_stake_accounts(
                address_id=str(address_id),
                **cursor_request(1).query_params(),
            )
            accounts = resp.stake_accounts or []
            return _stake_account_from_dto(accounts[0]) if accounts else None
        except Exception as e:
            raise self._handle_error(e) from e


def _raw(value: Any) -> Optional[str]:
    """The raw wire value of a generated enum: an unknown one keeps its string in ``.value``."""
    return None if value is None else getattr(value, "value", str(value))


def _eth_validator_from_dto(dto: Optional[TgvalidatordETHValidatorInfo]) -> Optional[ETHValidatorInfo]:
    if dto is None:
        return None
    return ETHValidatorInfo(
        id=dto.id,
        pubkey=dto.pubkey,
        status=dto.status,
        balance=dto.balance,
        network=dto.network,
        provider=dto.provider,
        address_id=dto.address_id,
    )


def _stake_account_from_dto(dto: Optional[TgvalidatordStakeAccount]) -> Optional[StakeAccount]:
    if dto is None:
        return None
    sol = dto.solana_stake_account
    return StakeAccount(
        id=dto.id,
        address_id=dto.address_id,
        account_address=dto.account_address,
        account_type=_raw(dto.account_type),
        created_at=dto.created_at,
        updated_at=dto.updated_at,
        updated_at_block=dto.updated_at_block,
        solana_stake_account=(
            None
            if sol is None
            else SolanaStakeAccount(
                derivation_index=sol.derivation_index,
                state=_raw(sol.state),
                validator_address=sol.validator_address,
                active_balance=sol.active_balance,
                inactive_balance=sol.inactive_balance,
                allow_merge=sol.allow_merge,
            )
        ),
    )
