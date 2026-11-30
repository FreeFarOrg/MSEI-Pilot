"""Read-only, bounded verifier for the DOSA Decision Registry JSONL chain."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64
SUPPORTED_REGISTRY_VERSION = "0.2.0"
SUPPORTED_ACTIONS = {
    "approve", "reject", "request_revision", "request_evidence", "defer",
    "investigate", "escalate", "acknowledge", "expire", "supersede",
}
MAX_REGISTRY_BYTES = 10 * 1024 * 1024
MAX_RECORDS = 100_000
HASH_RE = re.compile(r"^[0-9a-f]{64}$")


def _canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _record_hash(row: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical({k: v for k, v in row.items() if k != "record_hash"})).hexdigest()


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate_json_key:{key}")
        result[key] = value
    return result


def verify_registry(path: str | Path) -> dict[str, Any]:
    """Read and verify a registry chain without modifying the source file."""
    source = Path(path)
    if not source.exists():
        return {"valid": False, "decision": "HOLD", "reason": "registry_file_missing", "mode": "read_only"}
    raw = source.read_bytes()
    if len(raw) > MAX_REGISTRY_BYTES:
        return {"valid": False, "decision": "HOLD", "reason": "registry_size_limit_exceeded", "mode": "read_only"}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("registry_not_utf8") from exc

    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=_unique_object)
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"invalid_or_ambiguous_json_line:{line_no}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"registry_row_not_object:{line_no}")
        rows.append(row)
        if len(rows) > MAX_RECORDS:
            return {"valid": False, "decision": "HOLD", "reason": "registry_record_limit_exceeded", "mode": "read_only"}

    if not rows:
        return {"valid": True, "decision": "HOLD", "reason": "registry_empty_no_decisions_to_verify",
                "record_count": 0, "head_hash": GENESIS_HASH, "mode": "read_only"}

    previous, seen = GENESIS_HASH, set()
    for seq, row in enumerate(rows, 1):
        if row.get("registry_version") != SUPPORTED_REGISTRY_VERSION:
            raise ValueError(f"unsupported_registry_version:{seq}")
        sequence = row.get("sequence")
        if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence != seq:
            raise ValueError(f"invalid_sequence:{seq}")
        event_id = row.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError(f"missing_or_invalid_event_id:{seq}")
        if event_id in seen:
            raise ValueError(f"duplicate_event_id:{seq}")
        for field in ("decision_id", "report_id", "proposal_id", "occurred_at"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"required_field_invalid:{field}:{seq}")
        action = row.get("action")
        if not isinstance(action, str) or action not in SUPPORTED_ACTIONS:
            raise ValueError(f"unsupported_action:{seq}")
        for field in ("source", "actor", "scope"):
            if not isinstance(row.get(field), dict) or not row[field]:
                raise ValueError(f"required_object_invalid:{field}:{seq}")
        if row.get("previous_hash") != previous:
            raise ValueError(f"previous_hash_mismatch:{seq}")
        supplied_hash = row.get("record_hash")
        if not isinstance(supplied_hash, str) or not HASH_RE.fullmatch(supplied_hash):
            raise ValueError(f"record_hash_malformed:{seq}")
        actual = _record_hash(row)
        if supplied_hash != actual:
            raise ValueError(f"record_hash_mismatch:{seq}")
        seen.add(event_id)
        previous = actual

    return {"valid": True, "decision": "ALLOW", "record_count": len(rows),
            "head_hash": previous, "mode": "read_only"}
