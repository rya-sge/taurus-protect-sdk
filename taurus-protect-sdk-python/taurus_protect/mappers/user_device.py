"""User device mapper for converting OpenAPI DTOs to domain models."""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_create_user_device_pairing_reply import (
    TgvalidatordCreateUserDevicePairingReply,
)
from taurus_protect._internal.openapi.models.tgvalidatord_user_device_pairing_info import (
    TgvalidatordUserDevicePairingInfo,
)
from taurus_protect.mappers._base import safe_string
from taurus_protect.models.user_device import UserDevicePairing, UserDevicePairingInfo

if TYPE_CHECKING:
    pass  # For OpenAPI types when available


def user_device_pairing_from_dto(
    dto: Optional[TgvalidatordCreateUserDevicePairingReply],
) -> Optional[UserDevicePairing]:
    """Map the create-pairing reply, which carries only the pairing id."""
    if dto is None:
        return None
    return UserDevicePairing(pairing_id=safe_string(dto.pairing_id))


def user_device_pairing_info_from_dto(
    dto: Optional[TgvalidatordUserDevicePairingInfo],
) -> Optional[UserDevicePairingInfo]:
    """Map a generated pairing status, reading only the fields it has."""
    if dto is None:
        return None
    # The wire string, not the generated enum member: a status this SDK does not know
    # arrives as its raw value.
    status = dto.status
    return UserDevicePairingInfo(
        pairing_id=safe_string(dto.pairing_id),
        status=safe_string(getattr(status, "value", status)),
        api_key=safe_string(dto.api_key),
    )
