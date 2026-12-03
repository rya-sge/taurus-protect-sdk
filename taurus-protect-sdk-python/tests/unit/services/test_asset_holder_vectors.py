"""The asset-holder contract shared by the four SDKs (see the file's ``_comment``).

repeated_reread: an id the verified re-read returns more than once is excluded, and none
of its copies is used, whatever the copies say.
"""

import json
from pathlib import Path
from typing import Any, Dict, List

import pytest

from tests.unit.services.test_asset_holders_verification import (
    INTERNAL,
    WHITELISTED,
    Holders,
    holder,
    holders_page,
    page,
    whitelisted,
)

VECTORS_PATH = (
    Path(__file__).resolve().parents[4] / "scripts" / "resources" / "asset-holder-vectors.json"
)


def _load() -> dict:
    if not VECTORS_PATH.is_file():
        raise AssertionError(f"shared asset-holder vectors missing: {VECTORS_PATH}")
    with VECTORS_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


_DOC = _load()


def test_counts_match_the_file() -> None:
    assert _DOC["counts"] == {"repeated_reread": 4}
    assert len(_DOC["repeated_reread"]) == 4


@pytest.mark.parametrize("case", _DOC["repeated_reread"], ids=lambda c: c["description"])
def test_repeated_reread(case: Dict[str, Any]) -> None:
    h = Holders()
    internal = case["kind"] == "internal"
    assert internal or case["kind"] == "whitelisted", case["kind"]

    holders = [
        (
            holder(x["address"], INTERNAL, x["id"])
            if internal
            else holder(x["address"], WHITELISTED, None, x["id"])
        )
        for x in case["holders"]
    ]
    reread: List[Dict[str, Any]] = []
    for r in case["reread"]:
        if internal:
            signed = r["address"] if r["valid"] else "not " + r["address"]
            reread.append(h.managed(r["id"], r["address"], signed))
        else:
            row = whitelisted(r["id"], "ADDR" + r["id"])
            if not r["valid"]:
                # The fake six-step verifier fails a row by its hash, so the invalid copy
                # gets its own hash and the valid copy of the same id still verifies.
                row["metadata"]["hash"] = f"h{r['id']}-invalid"
                h.six_step.tampered.add(f"{r['id']}-invalid")
            reread.append(row)

    result, _ = h.query(holders_page(*holders), page(*reread))

    assert [(a.address, a.verified) for a in result.addresses] == [
        (address, True) for address in case["expect"]["kept"]
    ]
    want = case["expect"]["excluded"]
    assert [e.id for e in result.excluded_unverified] == [w["id"] for w in want]
    for got, w in zip(result.excluded_unverified, want):
        assert w["reason_contains"] in got.reason, got.reason
