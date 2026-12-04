"""Fee service for Taurus-PROTECT SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_fee import TgvalidatordFee
from taurus_protect.mappers.currency import currency_from_dto
from taurus_protect.models.staking import Fee
from taurus_protect.services._base import BaseService

if TYPE_CHECKING:
    from taurus_protect._internal.openapi.api.fee_api import FeeApi


class FeeService(BaseService):
    """
    Service for the current network fees.

    The fees endpoint returns one current fee per currency, nothing per amount or destination
    and no priority tiers. Same as the Go ``GetFeesV2``, Java ``getFees`` and TypeScript
    ``getFeesV2``.

    Until 1.1.0 this service had ``estimate(currency, amount, destination)`` and returned
    ``FeeEstimate`` with low/medium/high tiers. The endpoint has none of them and its rows carry
    no ``currency`` field, so ``list()`` always returned ``[]`` and ``estimate()`` an empty
    estimate. ``estimate`` is removed; filter ``list()`` instead.

    Example:
        >>> for fee in client.fees.list():
        ...     symbol = fee.currency_info.symbol if fee.currency_info else fee.currency_id
        ...     print(f"{symbol}: {fee.value} {fee.denom}")
    """

    def __init__(self, api_client: Any, fee_api: "FeeApi") -> None:
        """
        Initialize fee service.

        Args:
            api_client: The OpenAPI client instance.
            fee_api: The FeeApi service from OpenAPI client.
        """
        super().__init__(api_client)
        self._api = fee_api

    def list(self) -> List[Fee]:
        """
        List the current fee of every currency.

        Returns:
            One fee per currency the endpoint returns.

        Raises:
            APIError: If the API request fails.
        """
        try:
            resp = self._api.fee_service_get_fees_v2()
            return [fee for dto in resp.result or [] if (fee := _fee_from_dto(dto)) is not None]
        except Exception as e:
            raise self._handle_error(e) from e


def _fee_from_dto(dto: Optional[TgvalidatordFee]) -> Optional[Fee]:
    """Map a generated fee row, reading only the fields it has."""
    if dto is None:
        return None
    return Fee(
        currency_id=dto.currency_id,
        value=dto.value,
        denom=dto.denom,
        currency_info=currency_from_dto(dto.currency_info),
        update_date=dto.update_date,
    )
