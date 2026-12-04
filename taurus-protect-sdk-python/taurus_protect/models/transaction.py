"""Transaction models for Taurus-PROTECT SDK."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class TransactionAddressInfo(BaseModel):
    """A source or destination of a transaction. Same shape as the Go ``TransactionAddressInfo``."""

    address: Optional[str] = None
    label: Optional[str] = None
    customer_id: Optional[str] = None
    amount: Optional[str] = Field(default=None, description="Amount, in the smallest unit")
    amount_main_unit: Optional[str] = None
    type: Optional[str] = None
    internal_address_id: Optional[str] = None
    whitelisted_address_id: Optional[str] = None

    model_config = {"frozen": True}


class Transaction(BaseModel):
    """
    A blockchain transaction, as the transactions endpoint returns it.

    Carries the Go ``Transaction`` fields (plus ``request_id``, ``status``, ``network``,
    ``confirmation_block`` and ``is_confirmed``, which the wire also has). ``tx_hash`` is the wire's
    ``hash``, ``block_height`` its ``block`` and ``confirmed_at`` its ``confirmation_date``; those
    names are kept from 1.0.

    Until 1.1.0 ``block_height`` and ``created_at`` read fields the API does not have, so they were
    always empty, and ``wallet_id``, ``address_id``, ``block_hash`` and ``confirmations`` had no wire
    field at all; they are removed. ``created_at`` is replaced by ``reception_date``.
    """

    id: str = Field(description="Unique transaction identifier")
    unique_id: Optional[str] = None
    transaction_id: Optional[str] = None
    request_id: Optional[str] = Field(default=None, description="Associated request ID")
    tx_hash: Optional[str] = Field(default=None, description="Blockchain transaction hash (wire: hash)")
    direction: Optional[str] = Field(default=None, description="Direction (incoming/outgoing)")
    type: Optional[str] = None
    status: Optional[str] = Field(default=None, description="Transaction status")
    currency: Optional[str] = Field(default=None, description="Currency symbol")
    blockchain: Optional[str] = Field(default=None, description="Blockchain")
    network: Optional[str] = None
    amount: Optional[str] = Field(default=None, description="Amount, in the smallest unit")
    amount_main_unit: Optional[str] = None
    fee: Optional[str] = Field(default=None, description="Fee, in the smallest unit")
    fee_main_unit: Optional[str] = None
    block_height: Optional[int] = Field(default=None, description="Block number (wire: block)")
    confirmation_block: Optional[str] = None
    is_confirmed: Optional[bool] = None
    sources: List[TransactionAddressInfo] = Field(default_factory=list)
    destinations: List[TransactionAddressInfo] = Field(default_factory=list)
    reception_date: Optional[datetime] = Field(default=None, description="When the blockchain received it")
    confirmed_at: Optional[datetime] = Field(default=None, description="Confirmation time (wire: confirmationDate)")

    model_config = {"frozen": True}


class TransactionExport(BaseModel):
    """
    One transaction export.

    The export cannot page: the server always starts at the first matching row. When
    ``total_items`` exceeds the rows exported, raise the limit or narrow the filters.

    Attributes:
        content: The exported text, in the requested format.
        total_items: The server's count of matching transactions.
    """

    content: str = Field(default="", description="Exported text")
    total_items: int = Field(default=0, description="Matching transactions on the server")

    model_config = {"frozen": True}
