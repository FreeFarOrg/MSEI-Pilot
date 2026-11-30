"""Read-only adapter for the DOSA Decision Registry JSONL event chain."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def _canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _record_hash(row: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical({k: v for k, v in row.items() if k != "record_hash"})).hexdigest()


def verify_registry(path: str | Path) -> dict[str, Any]:
    """Read and verify a registry chain without modifying the source file."""
    source = Path(path)
    if not source.exists():
        return {"valid": False, "decision": "HOLD", "reason": "registry_file_missing"}
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid_json_line:{line_no}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"registry_row_not_object:{line_no}")
        rows.append(row)

    previous, seen = GENESIS_HASH, set()
    for seq, row in enumerate(rows, 1):
        event_id = row.get("event_id")
        if row.get("sequence") != seq:
            raise ValueError(f"invalid_sequence:{seq}")
        if not event_id or event_id in seen:
            raise ValueError(f"missing_or_duplicate_event_id:{seq}")
        if row.get("previous_hash") != previous:
            raise ValueError(f"previous_hash_mismatch:{seq}")
        actual = _record_hash(row)
        if row.get("record_hash") != actual:
            raise ValueError(f"record_hash_mismatch:{seq}")
        previous, _ = actual, seen.add(event_id)

    return {"valid": True, "decision": "ALLOW", "record_count": len(rows),
            "head_hash": previous, "mode": "read_only"}
