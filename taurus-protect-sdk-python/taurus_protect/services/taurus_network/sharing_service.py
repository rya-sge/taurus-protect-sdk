"""Sharing service for Taurus Network shared address/asset operations."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple

from taurus_protect._internal.openapi.models.tgvalidatord_tn_shared_address import (
    TgvalidatordTnSharedAddress,
)
from taurus_protect._internal.openapi.models.tgvalidatord_tn_shared_asset import (
    TgvalidatordTnSharedAsset,
)
from taurus_protect.models.pagination import CursorPage, cursor_page
from taurus_protect.models.taurus_network.sharing import (
    ListSharedAddressesOptions,
    ListSharedAssetsOptions,
)
from taurus_protect.services._base import BaseService

if TYPE_CHECKING:
    pass  # For OpenAPI types when available


@dataclass
class SharedAddressTrail:
    """
    One entry of a shared address's status history. Same shape as the Go ``SharedAddressTrail``.

    Until 1.1.0 this was ``(status, changed_at)``, read from a ``trail`` list the API does not
    have (it is ``trails``), so the history was always empty.
    """

    id: str = ""
    shared_address_id: str = ""
    address_status: str = ""
    comment: str = ""
    created_at: Optional[datetime] = None


@dataclass
class SharedAddress:
    """
    An address shared with another participant. Same shape as the Go ``SharedAddress``, without
    its proof of ownership (nothing verifies it yet; see TODOS.md).

    Until 1.1.0 ``address_id`` and ``key_value_attributes`` were read from fields the API does not
    have; the internal address is ``internal_address_id``.
    """

    id: str = ""
    internal_address_id: str = ""
    whitelisted_address_id: str = ""
    owner_participant_id: str = ""
    target_participant_id: str = ""
    blockchain: str = ""
    network: str = ""
    address: str = ""
    origin_label: str = ""
    origin_creation_date: Optional[datetime] = None
    origin_deletion_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    target_accepted_at: Optional[datetime] = None
    status: str = ""
    pledges_count: Optional[str] = None
    trails: List[SharedAddressTrail] = field(default_factory=list)


@dataclass
class SharedAssetTrail:
    """One entry of a shared asset's status history. Same shape as the Go ``SharedAssetTrail``."""

    id: str = ""
    shared_asset_id: str = ""
    asset_status: str = ""
    comment: str = ""
    created_at: Optional[datetime] = None


@dataclass
class SharedAsset:
    """
    A whitelisted asset shared between two participants. Same fields as the Go ``SharedAsset``.

    ``whitelisted_contract_id`` is the wire's ``wlContractAddressID``. Until 1.1.0 it was read
    from a name the API does not send, so it was always empty, and the asset's name, symbol,
    decimals, token id, kind, dates and history were not mapped.

    Attributes:
        id: The shared asset ID.
        owner_participant_id: The participant who shared the asset.
        target_participant_id: The participant the asset is shared with.
        whitelisted_contract_id: The underlying whitelisted contract address ID.
        blockchain: The blockchain.
        network: The network.
        name: Asset name.
        symbol: Asset symbol.
        decimals: Asset decimals.
        contract_address: The contract address.
        token_id: Token id (NFTs).
        kind: Asset kind.
        status: Current sharing status.
        origin_creation_date: When the owner created the asset.
        origin_deletion_date: When the owner deleted it, if it did.
        target_accepted_at: When the target accepted the share.
        target_rejected_at: When the target rejected it.
        created_at: When the sharing was created.
        updated_at: When the sharing was last updated.
        trails: The sharing's status history.
    """

    id: str = ""
    owner_participant_id: str = ""
    target_participant_id: str = ""
    whitelisted_contract_id: str = ""
    blockchain: str = ""
    network: str = ""
    name: str = ""
    symbol: str = ""
    decimals: str = ""
    contract_address: str = ""
    token_id: str = ""
    kind: str = ""
    status: str = ""
    origin_creation_date: Optional[datetime] = None
    origin_deletion_date: Optional[datetime] = None
    target_accepted_at: Optional[datetime] = None
    target_rejected_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    trails: List[SharedAssetTrail] = field(default_factory=list)


@dataclass
class ShareAddressRequest:
    """
    Request to share an address with a participant.

    Attributes:
        to_participant_id: The participant to share with.
        address_id: The internal address ID to share.
        key_value_attributes: Optional key-value attributes to attach.
    """

    to_participant_id: str
    address_id: str
    key_value_attributes: Optional[List[Dict[str, str]]] = None


@dataclass
class ShareWhitelistedAssetRequest:
    """
    Request to share a whitelisted asset with a participant.

    Attributes:
        to_participant_id: The participant to share with.
        whitelisted_contract_id: The whitelisted contract ID to share.
    """

    to_participant_id: str
    whitelisted_contract_id: str


def _raw(value: Any) -> str:
    """The raw wire value of a generated enum: an unknown one keeps its string in ``.value``."""
    return "" if value is None else str(getattr(value, "value", value))


def _shared_address_from_dto(dto: Optional[TgvalidatordTnSharedAddress]) -> Optional[SharedAddress]:
    """Convert a generated shared address to the domain model, reading only the fields it has."""
    if dto is None:
        return None
    return SharedAddress(
        id=dto.id or "",
        internal_address_id=dto.internal_address_id or "",
        whitelisted_address_id=dto.wladdress_id or "",
        owner_participant_id=dto.owner_participant_id or "",
        target_participant_id=dto.target_participant_id or "",
        blockchain=dto.blockchain or "",
        network=dto.network or "",
        address=dto.address or "",
        origin_label=dto.origin_label or "",
        origin_creation_date=dto.origin_creation_date,
        origin_deletion_date=dto.origin_deletion_date,
        created_at=dto.created_at,
        updated_at=dto.updated_at,
        target_accepted_at=dto.target_accepted_at,
        status=_raw(dto.status),
        pledges_count=dto.pledges_count,
        trails=[
            SharedAddressTrail(
                id=t.id or "",
                shared_address_id=t.shared_address_id or "",
                address_status=_raw(t.address_status),
                comment=t.comment or "",
                created_at=t.created_at,
            )
            for t in dto.trails or []
        ],
    )


def _shared_asset_from_dto(dto: Optional[TgvalidatordTnSharedAsset]) -> Optional[SharedAsset]:
    """Map a generated shared asset, reading only the fields it has."""
    if dto is None:
        return None
    return SharedAsset(
        id=dto.id or "",
        owner_participant_id=dto.owner_participant_id or "",
        target_participant_id=dto.target_participant_id or "",
        whitelisted_contract_id=dto.wl_contract_address_id or "",
        blockchain=dto.blockchain or "",
        network=dto.network or "",
        name=dto.name or "",
        symbol=dto.symbol or "",
        decimals=dto.decimals or "",
        contract_address=dto.contract_address or "",
        token_id=dto.token_id or "",
        kind=dto.kind or "",
        status=_raw(dto.status),
        origin_creation_date=dto.origin_creation_date,
        origin_deletion_date=dto.origin_deletion_date,
        target_accepted_at=dto.target_accepted_at,
        target_rejected_at=dto.target_rejected_at,
        created_at=dto.created_at,
        updated_at=dto.updated_at,
        trails=[
            SharedAssetTrail(
                id=t.id or "",
                shared_asset_id=t.shared_asset_id or "",
                asset_status=_raw(t.asset_status),
                comment=t.comment or "",
                created_at=t.created_at,
            )
            for t in dto.trails or []
        ],
    )


class SharingService(BaseService):
    """
    Service for Taurus Network shared address and asset operations.

    Provides methods to share, unshare, and list shared addresses and assets
    between Taurus Network participants.

    Example:
        >>> # List shared addresses
        >>> addresses, pagination = client.taurus_network.sharing.list_shared_addresses()
        >>> for addr in addresses:
        ...     print(f"{addr.id}: {addr.address} ({addr.status})")
        >>>
        >>> # Share an address
        >>> request = ShareAddressRequest(
        ...     to_participant_id="participant-123",
        ...     address_id="address-456",
        ... )
        >>> client.taurus_network.sharing.share_address(request)
    """

    def __init__(self, api_client: Any, shared_api: Any) -> None:
        """
        Initialize sharing service.

        Args:
            api_client: The OpenAPI client instance.
            shared_api: The TaurusNetworkSharedAddressAssetApi service.
        """
        super().__init__(api_client)
        self._shared_api = shared_api

    # =========================================================================
    # Shared Address Operations
    # =========================================================================

    def list_shared_addresses(
        self,
        options: Optional[ListSharedAddressesOptions] = None,
    ) -> Tuple[List[SharedAddress], CursorPage]:
        """
        List shared addresses, one page at a time.

        Args:
            options: Filters and page window.

        Returns:
            Tuple of (shared addresses, page).

        Raises:
            ValueError: If paging options are invalid.
            APIError: If API request fails.
        """
        opts = options or ListSharedAddressesOptions()
        req = opts.to_cursor_request()

        try:
            resp = self._shared_api.taurus_network_service_get_shared_addresses(
                participant_id=opts.participant_id,
                owner_participant_id=opts.owner_participant_id,
                target_participant_id=opts.target_participant_id,
                blockchain=opts.blockchain,
                network=opts.network,
                ids=opts.ids,
                statuses=opts.statuses,
                sort_order=opts.sort_order,
                **req.query_params(),
            )

            addresses = [
                x
                for dto in resp.shared_addresses or []
                if (x := _shared_address_from_dto(dto)) is not None
            ]
            return addresses, cursor_page(req.page_size, resp.cursor)
        except Exception as e:
            raise self._handle_error(e) from e

    def share_address(self, request: ShareAddressRequest) -> None:
        """
        Share an address with a Taurus Network participant.

        This will automatically create a whitelisted address to be
        approved/rejected on the target participant side.

        Args:
            request: Address sharing parameters.

        Raises:
            ValueError: If required fields are missing.
            APIError: If API request fails.
        """
        if request is None:
            raise ValueError("request cannot be None")
        self._validate_required(request.to_participant_id, "to_participant_id")
        self._validate_required(request.address_id, "address_id")

        try:
            body = {
                "toParticipantID": request.to_participant_id,
                "addressID": request.address_id,
            }

            if request.key_value_attributes:
                body["keyValueAttributes"] = request.key_value_attributes

            self._shared_api.taurus_network_service_share_address(body=body)
        except Exception as e:
            raise self._handle_error(e) from e

    def unshare_address(self, shared_address_id: str) -> None:
        """
        Unshare an address with a Taurus Network participant.

        The address must be shared with the participant to be unshared.
        Unsharing will update the status of the shared address but not
        delete it from the registry.

        Args:
            shared_address_id: The shared address ID to unshare.

        Raises:
            ValueError: If shared_address_id is empty.
            APIError: If API request fails.
        """
        self._validate_required(shared_address_id, "shared_address_id")

        try:
            self._shared_api.taurus_network_service_unshare_address(
                tn_shared_address_id=shared_address_id, body={}
            )
        except Exception as e:
            raise self._handle_error(e) from e

    # =========================================================================
    # Shared Asset Operations
    # =========================================================================

    def list_shared_assets(
        self,
        options: Optional[ListSharedAssetsOptions] = None,
    ) -> Tuple[List[SharedAsset], CursorPage]:
        """
        List shared whitelisted assets, one page at a time.

        Args:
            options: Filters and page window.

        Returns:
            Tuple of (shared assets, page).

        Raises:
            ValueError: If paging options are invalid.
            APIError: If API request fails.
        """
        opts = options or ListSharedAssetsOptions()
        req = opts.to_cursor_request()

        try:
            resp = self._shared_api.taurus_network_service_get_shared_assets(
                participant_id=opts.participant_id,
                owner_participant_id=opts.owner_participant_id,
                target_participant_id=opts.target_participant_id,
                blockchain=opts.blockchain,
                network=opts.network,
                ids=opts.ids,
                statuses=opts.statuses,
                sort_order=opts.sort_order,
                **req.query_params(),
            )

            assets = [
                x
                for dto in resp.shared_assets or []
                if (x := _shared_asset_from_dto(dto)) is not None
            ]
            return assets, cursor_page(req.page_size, resp.cursor)
        except Exception as e:
            raise self._handle_error(e) from e

    def share_whitelisted_asset(self, request: ShareWhitelistedAssetRequest) -> None:
        """
        Share a whitelisted asset with a Taurus Network participant.

        Args:
            request: Asset sharing parameters.

        Raises:
            ValueError: If required fields are missing.
            APIError: If API request fails.
        """
        if request is None:
            raise ValueError("request cannot be None")
        self._validate_required(request.to_participant_id, "to_participant_id")
        self._validate_required(request.whitelisted_contract_id, "whitelisted_contract_id")

        try:
            body = {
                "toParticipantID": request.to_participant_id,
                "whitelistedContractID": request.whitelisted_contract_id,
            }

            self._shared_api.taurus_network_service_share_whitelisted_asset(body=body)
        except Exception as e:
            raise self._handle_error(e) from e

    def unshare_whitelisted_asset(self, shared_asset_id: str) -> None:
        """
        Unshare a whitelisted asset with a Taurus Network participant.

        The asset must be shared with the participant to be unshared.
        Unsharing will update the status of the shared asset but not
        delete it from the registry.

        Args:
            shared_asset_id: The shared asset ID to unshare.

        Raises:
            ValueError: If shared_asset_id is empty.
            APIError: If API request fails.
        """
        self._validate_required(shared_asset_id, "shared_asset_id")

        try:
            self._shared_api.taurus_network_service_unshare_whitelisted_asset(
                tn_shared_asset_id=shared_asset_id, body={}
            )
        except Exception as e:
            raise self._handle_error(e) from e
