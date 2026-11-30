"""DOSA Decision Registry: append-only, tamper-evident local event stream."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64
ACTIONS = {
    "approve", "reject", "request_revision", "request_evidence", "defer",
    "investigate", "escalate", "acknowledge", "expire", "supersede",
}


def _canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _record_hash(record: dict[str, Any]) -> str:
    payload = {key: value for key, value in record.items() if key != "record_hash"}
    return _digest(payload)


def verify_chain(records: list[dict[str, Any]]) -> dict[str, Any]:
    previous = GENESIS_HASH
    seen: set[str] = set()
    for expected_sequence, record in enumerate(records, start=1):
        if record.get("sequence") != expected_sequence:
            raise ValueError(f"Invalid sequence at record {expected_sequence}.")
        event_id = record.get("event_id")
        if not event_id or event_id in seen:
            raise ValueError(f"Missing or duplicate event_id at record {expected_sequence}.")
        if record.get("previous_hash") != previous:
            raise ValueError(f"Broken previous_hash at record {expected_sequence}.")
        actual = _record_hash(record)
        if record.get("record_hash") != actual:
            raise ValueError(f"record_hash mismatch at record {expected_sequence}.")
        seen.add(event_id)
        previous = actual
    return {"valid": True, "record_count": len(records), "head_hash": previous}


def read_registry(path: str | Path) -> list[dict[str, Any]]:
    target = Path(path)
    if not target.exists():
        return []
    records: list[dict[str, Any]] = []
    for line_number, raw in enumerate(target.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON at line {line_number}: {exc.msg}") from exc
        if not isinstance(item, dict):
            raise ValueError(f"Registry line {line_number} must be a JSON object.")
        records.append(item)
    verify_chain(records)
    return records


def append_event(path: str | Path, event: dict[str, Any]) -> dict[str, Any]:
    """Append one event after validating the existing chain; never silently overwrite."""
    if event.get("action") not in ACTIONS:
        raise ValueError("Unsupported registry action.")
    required = ("event_id", "decision_id", "report_id", "proposal_id", "source", "actor", "occurred_at", "scope")
    if any(not event.get(key) for key in required):
        raise ValueError("Event is missing one or more required fields.")
    target = Path(path)
    records = read_registry(target)
    if any(item["event_id"] == event["event_id"] for item in records):
        raise ValueError("Duplicate event_id; registry is append-only.")
    previous = records[-1]["record_hash"] if records else GENESIS_HASH
    record = {
        "registry_version": "0.1.0",
        "sequence": len(records) + 1,
        **event,
        "previous_hash": previous,
    }
    record["record_hash"] = _record_hash(record)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    return record


def load_gsc_artifact_bundle(directory: str | Path, expected_repository: str) -> dict[str, Any]:
    """Read an extracted GSC bundle. This function never writes to the bundle."""
    root = Path(directory)

    def load(name: str) -> dict[str, Any]:
        path = root / name
        if not path.is_file():
            raise FileNotFoundError(f"Required GSC artifact file is missing: {name}")
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError(f"GSC artifact file must contain a JSON object: {name}")
        return value

    report = load("owner-report.json")
    ledger = load("event-ledger.json")
    snapshot = load("normalized-snapshot.json")
    repositories = {
        report.get("repository"),
        snapshot.get("repository", {}).get("full_name") if isinstance(snapshot.get("repository"), dict) else None,
    }
    if repositories != {expected_repository}:
        raise ValueError("GSC artifact repository does not match expected_repository.")
    snapshot_id = snapshot.get("snapshot_id")
    if not snapshot_id or report.get("snapshot_id") != snapshot_id:
        raise ValueError("GSC owner report and normalized snapshot do not share a snapshot_id.")
    return {
        "read_only": True,
        "repository": expected_repository,
        "snapshot_id": snapshot_id,
        "owner_report": report,
        "event_ledger": ledger,
        "normalized_snapshot": snapshot,
    }
