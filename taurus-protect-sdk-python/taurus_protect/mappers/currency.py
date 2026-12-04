"""Currency mapper for converting OpenAPI DTOs to domain models."""

from __future__ import annotations

from typing import Any, List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_asset_balance import (
    TgvalidatordAssetBalance,
)
from taurus_protect._internal.openapi.models.tgvalidatord_nft_collection_balance import (
    TgvalidatordNFTCollectionBalance,
)
from taurus_protect.mappers._base import safe_bool, safe_int, safe_string
from taurus_protect.models.currency import AssetBalance, Currency, NFTCollectionBalance


def currency_from_dto(dto: Any) -> Optional[Currency]:
    """
    Convert OpenAPI TgvalidatordCurrency to domain Currency.

    Args:
        dto: OpenAPI currency DTO (TgvalidatordCurrency).

    Returns:
        Domain Currency model or None if dto is None.
    """
    if dto is None:
        return None

    return Currency(
        id=safe_string(getattr(dto, "id", None)),
        name=getattr(dto, "name", None),
        symbol=getattr(dto, "symbol", None),
        blockchain=getattr(dto, "blockchain", None),
        network=getattr(dto, "network", None),
        decimals=safe_int(getattr(dto, "decimals", None)),
        logo_url=getattr(dto, "logo", None),
        enabled=(
            safe_bool(getattr(dto, "enabled", None))
            if getattr(dto, "enabled", None) is not None
            else True
        ),
        is_token=safe_bool(getattr(dto, "is_token", None)),
        contract_address=getattr(dto, "contract_address", None),
        display_name=getattr(dto, "display_name", None),
        type=getattr(dto, "type", None),
        coin_type_index=safe_string(getattr(dto, "coin_type_index", None)),
        token_id=safe_string(getattr(dto, "token_id", None)),
        wlca_id=safe_int(getattr(dto, "wlca_id", None)) if getattr(dto, "wlca_id", None) is not None else None,
        is_erc20=safe_bool(getattr(dto, "is_erc20", None)),
        is_fa12=safe_bool(getattr(dto, "is_fa12", None)),
        is_fa20=safe_bool(getattr(dto, "is_fa20", None)),
        is_nft=safe_bool(getattr(dto, "is_nft", None)),
        is_utxo_based=safe_bool(getattr(dto, "is_utxo_based", None)),
        is_account_based=safe_bool(getattr(dto, "is_account_based", None)),
        is_fiat=safe_bool(getattr(dto, "is_fiat", None)),
        has_staking=safe_bool(getattr(dto, "has_staking", None)),
    )


def currencies_from_dto(dtos: Optional[List[Any]]) -> List[Currency]:
    """
    Convert list of OpenAPI currency DTOs to domain Currencies.

    Args:
        dtos: List of OpenAPI currency DTOs.

    Returns:
        List of domain Currency models.
    """
    if dtos is None:
        return []
    return [c for dto in dtos if (c := currency_from_dto(dto)) is not None]


def asset_balance_from_dto(dto: Optional[TgvalidatordAssetBalance]) -> Optional[AssetBalance]:
    """Map a generated asset balance of the balances endpoint, reading only the fields it has."""
    if dto is None:
        return None
    asset, balance = dto.asset, dto.balance
    info = asset.currency_info if asset is not None else None
    return AssetBalance(
        currency_id=info.id if info is not None else None,
        currency=asset.currency if asset is not None else None,
        blockchain=info.blockchain if info is not None else None,
        network=info.network if info is not None else None,
        balance=safe_string(balance.total_confirmed) if balance is not None else None,
        pending_balance=balance.total_unconfirmed if balance is not None else None,
    )


def asset_balances_from_dto(dtos: Optional[List[Any]]) -> List[AssetBalance]:
    """
    Convert list of OpenAPI balance DTOs to domain AssetBalances.

    Args:
        dtos: List of OpenAPI balance DTOs.

    Returns:
        List of domain AssetBalance models.
    """
    if dtos is None:
        return []
    return [b for dto in dtos if (b := asset_balance_from_dto(dto)) is not None]


def nft_collection_balance_from_dto(
    dto: Optional[TgvalidatordNFTCollectionBalance],
) -> Optional[NFTCollectionBalance]:
    """Map a generated NFT collection balance: the collection is its currency, the count its balance."""
    if dto is None:
        return None
    info, balance = dto.currency_info, dto.balance
    return NFTCollectionBalance(
        collection_name=info.name if info is not None else None,
        contract_address=info.contract_address if info is not None else None,
        blockchain=info.blockchain if info is not None else None,
        network=info.network if info is not None else None,
        count=safe_int(balance.total_confirmed) if balance is not None else 0,
    )


def nft_collection_balances_from_dto(dtos: Optional[List[Any]]) -> List[NFTCollectionBalance]:
    """
    Convert list of OpenAPI NFT collection balance DTOs to domain NFTCollectionBalances.

    Args:
        dtos: List of OpenAPI NFT collection balance DTOs.

    Returns:
        List of domain NFTCollectionBalance models.
    """
    if dtos is None:
        return []
    return [b for dto in dtos if (b := nft_collection_balance_from_dto(dto)) is not None]
