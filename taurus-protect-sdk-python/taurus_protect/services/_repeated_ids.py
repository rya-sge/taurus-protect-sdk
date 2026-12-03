"""Ids an id-filtered re-read reply returns more than once."""

from __future__ import annotations

from typing import Iterable, Optional, Set


def repeated_ids(ids: Iterable[Optional[str]]) -> Set[str]:
    """
    Return the ids that occur more than once among one re-read reply's rows.

    Each id is requested once, so a reply naming one twice contradicts itself, and none
    of its copies is used: keeping the last one would let the order of the server's rows
    decide which row is believed. The four SDKs report such an id with
    :func:`repeated_id_reason` (TypeScript's ``verifyRowsById``);
    ``scripts/resources/asset-holder-vectors.json`` pins it.
    """
    seen: Set[str] = set()
    repeated: Set[str] = set()
    for row_id in ids:
        key = str(row_id)
        if key in seen:
            repeated.add(key)
        seen.add(key)
    return repeated


def repeated_id_reason(row_id: str) -> str:
    """The failure reported for an id a re-read reply returned more than once."""
    return f"row {row_id} was returned more than once"
