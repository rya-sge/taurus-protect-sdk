"""User device domain models for Taurus-PROTECT SDK."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class UserDevicePairing:
    """
    The pairing ``create_pairing`` starts. Same shape as the Go ``CreatePairingResult``.

    Until 1.1.0 it also had ``status``, ``created_at`` and ``expires_at``, which the reply does not
    carry; they were always empty and are removed.
    """

    pairing_id: str = ""


@dataclass
class UserDevicePairingInfo:
    """
    The status of a pairing. Same shape as the Go ``PairingStatusResult``.

    ``api_key`` is the device's API key, set once the pairing is approved; it is a credential, so it
    is left out of ``repr``. Until 1.1.0 this model had ``user_id``, ``device_name``,
    ``device_type``, ``encryption_key``, ``created_at`` and ``expires_at``, which the reply does not
    carry; they were always empty and are removed.
    """

    pairing_id: str = ""
    status: str = ""
    api_key: str = field(default="", repr=False)
