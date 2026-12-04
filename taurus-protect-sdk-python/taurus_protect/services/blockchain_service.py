"""Blockchain service for Taurus-PROTECT SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_blockchain_entity import (
    TgvalidatordBlockchainEntity,
)
from taurus_protect.errors import (
    NotFoundError,
)
from taurus_protect.mappers._base import safe_string
from taurus_protect.mappers.currency import currency_from_dto
from taurus_protect.models.blockchain import (
    Blockchain,
    DOTBlockchainInfo,
    EVMBlockchainInfo,
    XTZBlockchainInfo,
)
from taurus_protect.services._base import BaseService

if TYPE_CHECKING:
    pass  # For OpenAPI types when available


def blockchain_from_dto(dto: Optional[TgvalidatordBlockchainEntity]) -> Optional[Blockchain]:
    """
    Convert a generated blockchain to the domain model, reading only the fields it has.

    The reply identifies a blockchain by ``symbol`` (``"ETH"``); ``name`` is its display name
    (``"Ethereum"``). ``id`` is ``"<symbol>_<network>"``, which ``get_by_id`` parses.

    Args:
        dto: The generated blockchain.

    Returns:
        Blockchain model, or None if dto is None.
    """
    if dto is None:
        return None
    symbol = safe_string(dto.symbol)
    network = safe_string(dto.network)
    return Blockchain(
        id=f"{symbol}_{network}" if network else symbol,
        symbol=symbol,
        name=dto.name,
        network=network,
        chain_id=dto.chain_id,
        blackhole_address=dto.blackhole_address,
        confirmations=dto.confirmations,
        block_height=dto.block_height,
        is_layer2_chain=dto.is_layer2_chain,
        layer1_network=dto.layer1_network,
        base_currency=currency_from_dto(dto.base_currency),
        evm_info=None if dto.eth_info is None else EVMBlockchainInfo(chain_id=dto.eth_info.chain_id),
        dot_info=(
            None
            if dto.dot_info is None
            else DOTBlockchainInfo(
                current_era=dto.dot_info.current_era,
                max_nominations=dto.dot_info.max_nominations,
                fork_number=dto.dot_info.fork_number,
                fork_migrated_at=dto.dot_info.fork_migrated_at,
            )
        ),
        xtz_info=None if dto.xtz_info is None else XTZBlockchainInfo(current_cycle=dto.xtz_info.current_cycle),
    )


def blockchains_from_dto(dtos: Any) -> List[Blockchain]:
    """
    Convert a list of OpenAPI blockchain DTOs to domain models.

    Args:
        dtos: List of OpenAPI DTO objects.

    Returns:
        List of Blockchain models.
    """
    if dtos is None:
        return []
    return [b for dto in dtos if (b := blockchain_from_dto(dto)) is not None]


class BlockchainService(BaseService):
    """
    Service for blockchain operations.

    Provides methods to list supported blockchains and retrieve
    blockchain-specific information.

    Example:
        >>> # List all blockchains
        >>> blockchains = client.blockchains.list()
        >>> for bc in blockchains:
        ...     print(f"{bc.symbol} ({bc.network}): {bc.name}")
        >>>
        >>> # Get specific blockchain info
        >>> blockchain = client.blockchains.get("ETH", "mainnet")
        >>> print(f"Block height: {blockchain.block_height}")
    """

    def __init__(self, api_client: Any, blockchain_api: Any) -> None:
        """
        Initialize blockchain service.

        Args:
            api_client: The OpenAPI client instance.
            blockchain_api: The BlockchainAPI service from OpenAPI client.
        """
        super().__init__(api_client)
        self._blockchain_api = blockchain_api

    def list(
        self,
        blockchain: Optional[str] = None,
        network: Optional[str] = None,
        include_block_height: bool = False,
    ) -> List[Blockchain]:
        """
        List supported blockchains.

        Args:
            blockchain: Optional filter by blockchain name.
            network: Optional filter by network name.
            include_block_height: Whether to include current block height.
                                  Requires blockchain/network to be specified.

        Returns:
            List of supported blockchains.

        Raises:
            APIError: If API request fails.
        """
        try:
            resp = self._blockchain_api.blockchain_service_get_blockchains(
                blockchain=blockchain,
                network=network,
                include_block_height=include_block_height if include_block_height else None,
            )

            result = resp.blockchains
            return blockchains_from_dto(result) if result else []
        except Exception as e:
            raise self._handle_error(e) from e

    def get(
        self,
        blockchain: str,
        network: str = "mainnet",
        include_block_height: bool = False,
    ) -> Blockchain:
        """
        Get blockchain information.

        Args:
            blockchain: The blockchain name (e.g., "ETH", "BTC").
            network: The network name (default: "mainnet").
            include_block_height: Whether to include current block height.

        Returns:
            The blockchain information.

        Raises:
            ValueError: If blockchain is invalid.
            NotFoundError: If blockchain not found.
            APIError: If API request fails.
        """
        self._validate_required(blockchain, "blockchain")
        self._validate_required(network, "network")

        try:
            resp = self._blockchain_api.blockchain_service_get_blockchains(
                blockchain=blockchain,
                network=network,
                include_block_height=include_block_height if include_block_height else None,
            )

            result = resp.blockchains
            blockchains = blockchains_from_dto(result) if result else []

            if not blockchains:
                raise NotFoundError(f"Blockchain {blockchain}/{network} not found")

            # Return the first matching blockchain
            return blockchains[0]
        except Exception as e:
            raise self._handle_error(e) from e

    def get_by_id(self, blockchain_id: str) -> Blockchain:
        """
        Get blockchain by composite ID.

        The ID is expected in format "BLOCKCHAIN_NETWORK" (e.g., "ETH_mainnet").

        Args:
            blockchain_id: The blockchain ID.

        Returns:
            The blockchain information.

        Raises:
            ValueError: If blockchain_id is invalid.
            NotFoundError: If blockchain not found.
            APIError: If API request fails.
        """
        self._validate_required(blockchain_id, "blockchain_id")

        # Parse the ID
        parts = blockchain_id.split("_", 1)
        blockchain = parts[0]
        network = parts[1] if len(parts) > 1 else "mainnet"

        return self.get(blockchain=blockchain, network=network)
