"""Unit tests for user device mapper."""

import pytest

from taurus_protect.mappers.user_device import (
    user_device_pairing_from_dto,
    user_device_pairing_info_from_dto,
)


class TestUserDevicePairingFromDto:
    """The create-pairing reply carries only ``pairingID``; status and dates were never sent."""

    def test_maps_all_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_create_user_device_pairing_reply import (  # noqa: E501
            TgvalidatordCreateUserDevicePairingReply,
        )

        dto = TgvalidatordCreateUserDevicePairingReply.from_dict({"pairingID": "pair-1"})
        assert user_device_pairing_from_dto(dto).pairing_id == "pair-1"

    def test_returns_none_for_none(self) -> None:
        assert user_device_pairing_from_dto(None) is None


class TestUserDevicePairingInfoFromDto:
    """From wire JSON: ``status``, ``pairingID`` and ``apiKey``; no other field is sent."""

    def test_maps_all_fields(self) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_user_device_pairing_info import (
            TgvalidatordUserDevicePairingInfo,
        )

        dto = TgvalidatordUserDevicePairingInfo.from_dict(
            {"status": "APPROVED", "pairingID": "pair-1", "apiKey": "key-secret"}
        )
        result = user_device_pairing_info_from_dto(dto)
        assert (result.pairing_id, result.status, result.api_key) == ("pair-1", "APPROVED", "key-secret")
        # The device's API key is a credential: it must not show in a log line.
        assert "key-secret" not in repr(result)

    @pytest.mark.parametrize("wire", ["APPROVED", "FUTURE_STATUS"], ids=["known", "unknown"])
    def test_status_is_the_wire_string_not_the_enum_member(self, wire: str) -> None:
        from taurus_protect._internal.openapi.models.tgvalidatord_user_device_pairing_info import (
            TgvalidatordUserDevicePairingInfo,
        )

        result = user_device_pairing_info_from_dto(TgvalidatordUserDevicePairingInfo.from_dict({"status": wire, "pairingID": "p"}))

        assert type(result.status) is str
        assert result.status == wire

    def test_returns_none_for_none(self) -> None:
        assert user_device_pairing_info_from_dto(None) is None
