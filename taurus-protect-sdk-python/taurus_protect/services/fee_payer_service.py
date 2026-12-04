"""Fee payer service for Taurus-PROTECT SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional, Tuple

from taurus_protect._internal.openapi.models.tgvalidatord_fee_payer import TgvalidatordFeePayer
from taurus_protect._internal.openapi.models.tgvalidatord_fee_payer_envelope import (
    TgvalidatordFeePayerEnvelope,
)
from taurus_protect.errors import (
    NotFoundError,
)
from taurus_protect.models.pagination import (
    PLUS_ROWS,
    Pagination,
    offset_pagination,
    offset_query,
    resolve_offset,
    resolve_page_size,
)
from taurus_protect.models.staking import (
    FeePayer,
    FeePayerEth,
    FeePayerEthLocal,
    FeePayerEthRemote,
    FeePayerInfo,
)
from taurus_protect.services._base import BaseService

if TYPE_CHECKING:
    from taurus_protect._internal.openapi.api.fee_payers_api import FeePayersApi


class FeePayerService(BaseService):
    """
    Service for fee payer management.

    Fee payers are accounts used to pay transaction fees on behalf of
    other accounts. This is commonly used for:

    - Gas station networks (meta-transactions)
    - Sponsored transactions
    - Account abstraction patterns

    Example:
        >>> # List all fee payers
        >>> fee_payers, pagination = client.fee_payers.list(limit=100)
        >>> for fp in fee_payers:
        ...     print(f"{fp.id}: {fp.name} on {fp.blockchain}")
        >>>
        >>> # Get a specific fee payer
        >>> fee_payer = client.fee_payers.get(fee_payer_id="fp-123")
        >>> print(fee_payer.fee_payer_info.eth.kind)
    """

    def __init__(self, api_client: Any, fee_payers_api: "FeePayersApi") -> None:
        """
        Initialize fee payer service.

        Args:
            api_client: The OpenAPI client instance.
            fee_payers_api: The FeePayersApi service from OpenAPI client.
        """
        super().__init__(api_client)
        self._api = fee_payers_api

    def list(
        self,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        blockchain: Optional[str] = None,
        network: Optional[str] = None,
    ) -> Tuple[List[FeePayer], Pagination]:
        """
        List fee payers, one page at a time.

        Args:
            limit: Page size (default 20, max 100).
            offset: Number of fee payers to skip; pass ``pagination.next_offset``.
            blockchain: Optional filter by blockchain type.
            network: Optional filter by network identifier.

        Returns:
            Tuple of (fee payers, pagination).

        Raises:
            ValueError: If limit or offset are invalid.
            APIError: If the API request fails.

        Example:
            >>> fee_payers, pagination = client.fee_payers.list()
            >>> print(f"Total: {pagination.total_items}")
            >>>
            >>> # Filter by blockchain
            >>> fee_payers, _ = client.fee_payers.list(blockchain="SOL")
        """
        page_size = resolve_page_size(limit, "limit")
        start = resolve_offset(offset)

        try:
            resp = self._api.fee_payer_service_get_fee_payers(
                blockchain=blockchain,
                network=network,
                **offset_query(page_size, start),
            )

            rows = resp.result or []
            fee_payers = [fp for dto in rows if (fp := self._map_fee_payer(dto)) is not None]
            pagination = offset_pagination(
                PLUS_ROWS,
                limit=page_size,
                offset=start,
                served_rows=len(rows),
                total_items=resp.total_items,
                excluded=len(rows) - len(fee_payers),
            )
            return fee_payers, pagination

        except Exception as e:
            raise self._handle_error(e) from e

    def get(self, fee_payer_id: str) -> FeePayer:
        """
        Get a fee payer by ID.

        Args:
            fee_payer_id: The fee payer ID to retrieve.

        Returns:
            The fee payer.

        Raises:
            ValueError: If fee_payer_id is empty.
            NotFoundError: If the fee payer is not found.
            APIError: If the API request fails.

        Example:
            >>> fee_payer = client.fee_payers.get(fee_payer_id="fp-123")
            >>> print(f"{fee_payer.name} on {fee_payer.blockchain}")
        """
        self._validate_required(fee_payer_id, "fee_payer_id")

        try:
            resp = self._api.fee_payer_service_get_fee_payer(id=fee_payer_id)

            # The reply's field is ``feepayer``. This read ``result`` / ``fee_payer``, which the
            # reply does not have, then mapped the reply object itself: it has no id, so every
            # get raised NotFoundError.
            fee_payer = self._map_fee_payer(resp.feepayer)
            if fee_payer is None:
                raise NotFoundError(f"Fee payer {fee_payer_id} not found")

            return fee_payer

        except Exception as e:
            raise self._handle_error(e) from e

    def _map_fee_payer(self, dto: Optional[TgvalidatordFeePayerEnvelope]) -> Optional[FeePayer]:
        """Map a generated fee payer envelope (a list row, or a get reply's ``feepayer``).

        Reads only fields the generated envelope has. It used to read ``address``,
        ``balance``, ``status`` and ``updated_at`` through ``getattr``; the wire has none of
        them, so they were always empty and ``status`` always read ``"active"``.
        """
        if dto is None or not dto.id:
            return None
        return FeePayer(
            id=dto.id,
            tenant_id=dto.tenant_id,
            blockchain=dto.blockchain or "",
            network=dto.network or "",
            name=dto.name,
            created_at=dto.creation_date,
            fee_payer_info=_fee_payer_info(dto.fee_payer),
        )


def _forwarder_kind(value: Any) -> Optional[str]:
    """The raw wire value of a generated enum: an unknown one keeps its string in ``.value``."""
    return None if value is None else getattr(value, "value", str(value))


def _fee_payer_info(dto: Optional[TgvalidatordFeePayer]) -> Optional[FeePayerInfo]:
    if dto is None:
        return None
    eth = dto.eth
    return FeePayerInfo(
        blockchain=dto.blockchain,
        eth=(
            None
            if eth is None
            else FeePayerEth(
                kind=eth.kind,
                local=(
                    None
                    if eth.local is None
                    else FeePayerEthLocal(
                        address_id=eth.local.address_id,
                        forwarder_address_id=eth.local.forwarder_address_id,
                        auto_approve=eth.local.auto_approve,
                        creator_address_id=eth.local.creator_address_id,
                        forwarder_kind=_forwarder_kind(eth.local.forwarder_kind),
                    )
                ),
                remote=(
                    None
                    if eth.remote is None
                    else FeePayerEthRemote(
                        url=eth.remote.url,
                        username=eth.remote.username,
                        from_address_id=eth.remote.from_address_id,
                        forwarder_address=eth.remote.forwarder_address,
                        forwarder_address_id=eth.remote.forwarder_address_id,
                        creator_address=eth.remote.creator_address,
                        creator_address_id=eth.remote.creator_address_id,
                        forwarder_kind=_forwarder_kind(eth.remote.forwarder_kind),
                    )
                ),
            )
        ),
    )
