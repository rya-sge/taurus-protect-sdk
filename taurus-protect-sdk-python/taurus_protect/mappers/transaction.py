"""Transaction mapper for Taurus-PROTECT SDK."""

from __future__ import annotations

from typing import List, Optional

from taurus_protect._internal.openapi.models.tgvalidatord_address_info import (
    TgvalidatordAddressInfo,
)
from taurus_protect._internal.openapi.models.tgvalidatord_transaction import TgvalidatordTransaction
from taurus_protect.mappers._base import safe_int, safe_string
from taurus_protect.models.transaction import Transaction, TransactionAddressInfo


def _address_info(dto: TgvalidatordAddressInfo) -> TransactionAddressInfo:
    return TransactionAddressInfo(
        address=dto.address,
        label=dto.label,
        customer_id=dto.customer_id,
        amount=dto.amount,
        amount_main_unit=dto.amount_main_unit,
        type=dto.type,
        internal_address_id=dto.internal_address_id,
        whitelisted_address_id=dto.whitelisted_address_id,
    )


def map_transaction(dto: TgvalidatordTransaction) -> Transaction:
    """Map a generated transaction to the domain model, reading only the fields it has."""
    return Transaction(
        id=safe_string(dto.id) or "",
        unique_id=dto.unique_id,
        transaction_id=dto.transaction_id,
        request_id=dto.request_id,
        tx_hash=dto.hash,
        direction=dto.direction,
        type=dto.type,
        status=dto.status,
        currency=dto.currency,
        blockchain=dto.blockchain,
        network=dto.network,
        amount=dto.amount,
        amount_main_unit=dto.amount_main_unit,
        fee=dto.fee,
        fee_main_unit=dto.fee_main_unit,
        block_height=safe_int(dto.block) or None,
        confirmation_block=dto.confirmation_block,
        is_confirmed=dto.is_confirmed,
        sources=[_address_info(a) for a in dto.sources or []],
        destinations=[_address_info(a) for a in dto.destinations or []],
        reception_date=dto.reception_date,
        confirmed_at=dto.confirmation_date,
    )


def map_transactions(dtos: Optional[List[TgvalidatordTransaction]]) -> List[Transaction]:
    """Map a list of generated transactions to domain models."""
    if not dtos:
        return []
    return [map_transaction(dto) for dto in dtos]
