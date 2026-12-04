"""The strict base64 contract shared by the four SDKs.

Padding required, only CR and LF may wrap lines, every other character outside the standard
alphabet rejected (Go's ``base64.StdEncoding``). This decoder decides what bytes a governance
signature covers, so what a string MEANS must agree byte-for-byte across the SDKs. Until
2026-12-02 this one also stripped spaces, tabs and other whitespace.
"""

import json
from pathlib import Path

import pytest

from taurus_protect._strict_base64 import strict_b64decode

VECTORS_PATH = Path(__file__).resolve().parents[4] / "scripts" / "resources" / "strict-base64-vectors.json"
EXPECTED_COUNTS = {"accept": 10, "reject": 20}


def _load() -> dict:
    if not VECTORS_PATH.is_file():
        raise AssertionError(f"shared strict base64 vectors missing: {VECTORS_PATH}")
    with VECTORS_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


_DOC = _load()


def test_counts_match_the_file() -> None:
    assert _DOC["counts"] == EXPECTED_COUNTS
    assert len(_DOC["accept"]) == EXPECTED_COUNTS["accept"]
    assert len(_DOC["reject"]) == EXPECTED_COUNTS["reject"]


@pytest.mark.parametrize("vector", _DOC["accept"], ids=lambda v: v["name"])
def test_accepts(vector: dict) -> None:
    assert strict_b64decode(vector["input"]).hex() == vector["decoded_hex"]


@pytest.mark.parametrize("vector", _DOC["reject"], ids=lambda v: v["name"])
def test_rejects(vector: dict) -> None:
    with pytest.raises(ValueError):
        strict_b64decode(vector["input"])
