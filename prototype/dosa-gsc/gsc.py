"""DOSA GitHub Snapshot Collector (GSC) v0.1.

Pure, deterministic normalization and comparison of read-only GitHub snapshots.
Network access and authentication are intentionally handled outside this module.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RESOURCE_KEYS = ("branches", "pull_requests", "issues", "workflow_runs", "commits")
IDENTITY_KEYS = {
    "branches": "name",
    "pull_requests": "number",
    "issues": "number",
    "workflow_runs": "id",
    "commits": "sha",
}


def _timestamp(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("captured_at must be a non-empty ISO-8601 timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("captured_at must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def normalize_snapshot(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate required structure and produce a stable, hashable snapshot."""
    if not isinstance(raw, dict):
        raise ValueError("snapshot must be a JSON object")
    repository = raw.get("repository")
    if not isinstance(repository, dict) or not repository.get("full_name"):
        raise ValueError("repository.full_name is required")

    normalized: dict[str, Any] = {
        "schema_version": "0.1.0",
        "captured_at": _timestamp(raw.get("captured_at")),
        "repository": {
            "full_name": str(repository["full_name"]),
            "default_branch": repository.get("default_branch"),
            "visibility": repository.get("visibility"),
            "archived": repository.get("archived"),
        },
        "scope": raw.get("scope", {}),
        "coverage": {},
    }

    coverage = raw.get("coverage", {})
    for collection in RESOURCE_KEYS:
        records = raw.get(collection, [])
        if not isinstance(records, list):
            raise ValueError(f"{collection} must be an array")
        identity_key = IDENTITY_KEYS[collection]
        seen: set[str] = set()
        clean: list[dict[str, Any]] = []
        for item in records:
            if not isinstance(item, dict) or item.get(identity_key) is None:
                raise ValueError(f"Every {collection} record requires {identity_key}")
            identity = str(item[identity_key])
            if identity in seen:
                raise ValueError(f"Duplicate {collection} identity: {identity}")
            seen.add(identity)
            clean.append(item)
        clean.sort(key=lambda item: str(item[identity_key]))
        normalized[collection] = clean
        collection_coverage = coverage.get(collection, {})
        normalized["coverage"][collection] = {
            "complete": bool(collection_coverage.get("complete", False)),
            "scope": str(collection_coverage.get("scope", "unspecified")),
            "record_count": len(clean),
        }

    normalized["snapshot_id"] = _digest({
        key: value for key, value in normalized.items()
        if key not in {"captured_at", "snapshot_id"}
    })
    return normalized


def compare_snapshots(previous: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    """Compare two normalized snapshots and emit deterministic change events.

    Removal events are emitted only when the current collection is explicitly
    marked complete. This prevents false deletion alerts from truncated samples.
    """
    before = normalize_snapshot(previous)
    after = normalize_snapshot(current)
    if before["repository"]["full_name"].casefold() != after["repository"]["full_name"].casefold():
        raise ValueError("Snapshots belong to different repositories")
    if before["captured_at"] > after["captured_at"]:
        raise ValueError("Current snapshot cannot predate previous snapshot")

    events: list[dict[str, Any]] = []
    coverage_warnings: list[str] = []

    def emit(kind: str, collection: str, identity: str,
             old: dict[str, Any] | None, new: dict[str, Any] | None) -> None:
        event_body = {
            "event_type": kind,
            "collection": collection,
            "resource_id": identity,
            "before": old,
            "after": new,
            "previous_snapshot_id": before["snapshot_id"],
            "current_snapshot_id": after["snapshot_id"],
        }
        events.append({
            "event_id": "GSC-" + _digest(event_body)[:24].upper(),
            **event_body,
            "observed_at": after["captured_at"],
            "source": "github_snapshot_comparison",
        })

    for collection in RESOURCE_KEYS:
        identity_key = IDENTITY_KEYS[collection]
        old_map = {str(x[identity_key]): x for x in before[collection]}
        new_map = {str(x[identity_key]): x for x in after[collection]}
        for identity in sorted(new_map.keys() - old_map.keys()):
            emit("added", collection, identity, None, new_map[identity])
        for identity in sorted(old_map.keys() & new_map.keys()):
            if _canonical(old_map[identity]) != _canonical(new_map[identity]):
                emit("changed", collection, identity, old_map[identity], new_map[identity])
        if after["coverage"][collection]["complete"]:
            for identity in sorted(old_map.keys() - new_map.keys()):
                emit("removed", collection, identity, old_map[identity], None)
        elif old_map.keys() - new_map.keys():
            coverage_warnings.append(
                f"{collection}: removals suppressed because current coverage is incomplete"
            )

    events.sort(key=lambda item: (item["collection"], item["resource_id"], item["event_type"]))
    return {
        "schema_version": "0.1.0",
        "repository": after["repository"]["full_name"],
        "previous_snapshot_id": before["snapshot_id"],
        "current_snapshot_id": after["snapshot_id"],
        "compared_at": after["captured_at"],
        "event_count": len(events),
        "events": events,
        "coverage_warnings": coverage_warnings,
        "status": "warning" if coverage_warnings else "pass",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize or compare DOSA GSC snapshots")
    parser.add_argument("--current", required=True, help="Current snapshot JSON")
    parser.add_argument("--previous", help="Previous snapshot JSON; omit for normalization only")
    parser.add_argument("--output", required=True, help="Output JSON path")
    args = parser.parse_args()

    current_raw = json.loads(Path(args.current).read_text(encoding="utf-8"))
    if args.previous:
        previous_raw = json.loads(Path(args.previous).read_text(encoding="utf-8"))
        result = compare_snapshots(previous_raw, current_raw)
    else:
        result = normalize_snapshot(current_raw)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
