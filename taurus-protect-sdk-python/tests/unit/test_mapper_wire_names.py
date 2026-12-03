"""No Python mapper may read a field name its wire type does not have.

A mapper reading ``getattr(dto, "x", None)`` for a field the generated type lacks yields a model
field that is always empty, and a SimpleNamespace test fixture carrying the invented name hides
it. That is how FeeEstimate, StakingInfo, Validator, Exchange and Blockchain came to be invented
shapes, fees.list() always returned [], and create_settlement / create_lending_offer sent field
names the server ignores.

For each function in ``services/`` and ``mappers/`` that reads three or more attributes of its
first parameter through getattr, this finds the generated model whose fields best match the
names read, and reports the names that model lacks. It is a heuristic (the best match is not
always the real type), so a finding is a prompt to check, not proof.

ALLOWED lists the findings left when this test was added (2026-12-03), for a later pass (see
TODOS.md). A NEW finding fails: read the row through its generated type instead (``dto.field``,
fixtures built with ``Model.from_dict(wire_json)``). A FIXED finding fails too, until its entry is
removed, so the list only shrinks.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Dict, FrozenSet, Set, Tuple

ROOT = Path(__file__).resolve().parents[2]

ALLOWED: Dict[Tuple[str, str], FrozenSet[str]] = {
    ("taurus_protect/mappers/action.py", "action_trail_from_dto"): frozenset(
        {"status", "timestamp"}
    ),
    ("taurus_protect/mappers/audit.py", "audit_from_dto"): frozenset({"timestamp", "type"}),
    ("taurus_protect/mappers/currency.py", "currency_from_dto"): frozenset(
        {"logo_url", "token_contract_address"}
    ),
    ("taurus_protect/mappers/currency.py", "asset_balance_from_dto"): frozenset({"balance"}),
    ("taurus_protect/mappers/currency.py", "nft_collection_balance_from_dto"): frozenset(
        {"balance", "collection_name", "count"}
    ),
    ("taurus_protect/mappers/request.py", "request_trail_from_dto"): frozenset({"timestamp"}),
    (
        "taurus_protect/mappers/taurus_network/participant.py",
        "participant_attribute_from_dto",
    ): frozenset({"created_at", "shared", "updated_at"}),
    ("taurus_protect/mappers/taurus_network/pledge.py", "pledge_trail_from_dto"): frozenset(
        {"actor", "timestamp"}
    ),
    ("taurus_protect/mappers/taurus_network/pledge.py", "pledge_action_trail_from_dto"): frozenset(
        {"actor", "timestamp"}
    ),
    (
        "taurus_protect/mappers/taurus_network/pledge.py",
        "pledge_withdrawal_trail_from_dto",
    ): frozenset({"actor", "timestamp"}),
    ("taurus_protect/mappers/token_metadata.py", "fa_token_metadata_from_dto"): frozenset(
        {"symbol"}
    ),
    ("taurus_protect/mappers/token_metadata.py", "crypto_punk_metadata_from_dto"): frozenset(
        {"image_url", "punk_index"}
    ),
    ("taurus_protect/mappers/transaction.py", "map_transaction"): frozenset(
        {
            "address_id",
            "block_hash",
            "block_height",
            "block_number",
            "confirmations",
            "confirmed_at",
            "created_at",
            "creation_date",
            "tx_hash",
            "wallet_id",
        }
    ),
    ("taurus_protect/mappers/user_device.py", "user_device_pairing_from_dto"): frozenset(
        {"creation_date", "expiration_date"}
    ),
    ("taurus_protect/mappers/user_device.py", "user_device_pairing_info_from_dto"): frozenset(
        {"device_name", "device_type", "encryption_key", "expiration_date", "pairing_id"}
    ),
    ("taurus_protect/mappers/wallet.py", "wallet_attribute_from_dto"): frozenset({"is_file"}),
    ("taurus_protect/mappers/wallet.py", "balance_history_point_from_dto"): frozenset(
        {"timestamp"}
    ),
    ("taurus_protect/services/asset_service.py", "asset_from_dto"): frozenset(
        {"currency", "currency_id", "logo_url"}
    ),
    ("taurus_protect/services/fiat_service.py", "fiat_currency_from_dto"): frozenset(
        {"code", "currency"}
    ),
    (
        "taurus_protect/services/taurus_network/lending_service.py",
        "_lending_offer_from_dto",
    ): frozenset({"currency_id"}),
    (
        "taurus_protect/services/taurus_network/lending_service.py",
        "_lending_agreement_transaction_from_dto",
    ): frozenset({"amount", "transaction_type"}),
    (
        "taurus_protect/services/taurus_network/sharing_service.py",
        "_shared_asset_from_dto",
    ): frozenset({"whitelisted_contract_id"}),
    ("taurus_protect/services/whitelisted_asset_service.py", "_map_asset_from_dto"): frozenset(
        {"created_at"}
    ),
}

# Not a mapper: reads an exception, not a generated model.
NOT_A_MAPPER = {("taurus_protect/services/_base.py", "_handle_error")}


def _generated_fields() -> Dict[str, Set[str]]:
    fields: Dict[str, Set[str]] = {}
    for f in (ROOT / "taurus_protect/_internal/openapi/models").glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for cls in re.findall(r"^class (\w+)\(BaseModel\):", text, re.M):
            fields[cls] = set(re.findall(r"^    (\w+): ", text, re.M)) - {"additional_properties"}
    return fields


def _findings() -> Dict[Tuple[str, str], Set[str]]:
    fields = _generated_fields()
    found: Dict[Tuple[str, str], Set[str]] = {}
    files = sorted((ROOT / "taurus_protect/services").rglob("*.py")) + sorted(
        (ROOT / "taurus_protect/mappers").rglob("*.py")
    )
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        for fn in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if not isinstance(fn, ast.FunctionDef):
                continue
            params = [a.arg for a in fn.args.args if a.arg != "self"]
            if not params or (rel, fn.name) in NOT_A_MAPPER:
                continue
            names = {
                n.args[1].value
                for n in ast.walk(fn)
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == "getattr"
                and len(n.args) >= 2
                and isinstance(n.args[0], ast.Name)
                and n.args[0].id == params[0]
                and isinstance(n.args[1], ast.Constant)
                and isinstance(n.args[1].value, str)
            }
            snake = {x for x in names if not re.search(r"[A-Z]", x)}
            if len(names) < 3 or not snake:
                continue
            best = max(fields, key=lambda c: (len(snake & fields[c]), -len(fields[c])))
            missing = snake - fields[best]
            if missing:
                found[(rel, fn.name)] = missing
    return found


def test_no_mapper_reads_a_field_its_wire_type_lacks() -> None:
    found = _findings()
    new = {
        k: sorted(v - ALLOWED.get(k, frozenset()))
        for k, v in found.items()
        if v - ALLOWED.get(k, frozenset())
    }
    assert (
        not new
    ), f"mappers read field names their generated type lacks (read through the type instead): {new}"


def test_the_allowlist_only_shrinks() -> None:
    found = _findings()
    stale = {
        k: sorted(v - found.get(k, set())) for k, v in ALLOWED.items() if v - found.get(k, set())
    }
    assert not stale, f"fixed: remove these from ALLOWED: {stale}"
