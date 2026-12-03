"""Token metadata mapper for converting OpenAPI DTOs to domain models."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_crypto_punk_metadata import (
    TgvalidatordCryptoPunkMetadata,
)
from taurus_protect._internal.openapi.models.tgvalidatord_fa_token_metadata import (
    TgvalidatordFATokenMetadata,
)
from taurus_protect.mappers._base import safe_string
from taurus_protect.models.token_metadata import (
    CryptoPunkMetadata,
    FATokenMetadata,
    TokenMetadata,
)

if TYPE_CHECKING:
    pass  # For OpenAPI types when available


def token_metadata_from_dto(dto: Any) -> Optional[TokenMetadata]:
    """
    Convert OpenAPI TgvalidatordERCTokenMetadata to domain TokenMetadata.

    Args:
        dto: OpenAPI token metadata DTO.

    Returns:
        Domain TokenMetadata model or None if dto is None.
    """
    if dto is None:
        return None

    return TokenMetadata(
        name=safe_string(getattr(dto, "name", None)),
        description=safe_string(getattr(dto, "description", None)),
        decimals=safe_string(getattr(dto, "decimals", None)),
        uri=safe_string(getattr(dto, "uri", None)),
        data_type=safe_string(getattr(dto, "data_type", None)),
        base64_data=safe_string(getattr(dto, "base64_data", None)),
    )


def fa_token_metadata_from_dto(dto: Optional[TgvalidatordFATokenMetadata]) -> Optional[FATokenMetadata]:
    """
    Convert OpenAPI TgvalidatordFATokenMetadata to domain FATokenMetadata.

    Args:
        dto: OpenAPI FA token metadata DTO.

    Returns:
        Domain FATokenMetadata model or None if dto is None.
    """
    if dto is None:
        return None

    return FATokenMetadata(
        name=safe_string(dto.name),
        symbol=safe_string(dto.symbol),
        decimals=safe_string(dto.decimals),
        uri=safe_string(dto.uri),
        data_type=safe_string(dto.data_type),
        base64_data=safe_string(dto.base64_data),
    )


def crypto_punk_metadata_from_dto(
    dto: Optional[TgvalidatordCryptoPunkMetadata],
) -> Optional[CryptoPunkMetadata]:
    """Map generated CryptoPunk metadata, reading only the fields it has."""
    if dto is None:
        return None
    return CryptoPunkMetadata(
        punk_index=safe_string(dto.punk_id),
        image_url=safe_string(dto.image),
        attributes=dto.punk_attributes,
    )
