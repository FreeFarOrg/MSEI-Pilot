"""Minimal management-report builder with explicit epistemic classes."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

SCHEMA_VERSION = "0.1.0"
ALLOWED_CLASSES = {"observed_fact", "agent_claim", "supervisor_inference", "recommendation"}


def build_report(*, report_id: str, generated_at: str, evidence: list[dict[str, Any]],
                 items: list[dict[str, Any]], policy_version: str) -> dict[str, Any]:
    """Build a report envelope; does not create or imply an owner decision."""
    if not isinstance(report_id, str) or not report_id.strip():
        raise ValueError("report_id_required")
    try:
        timestamp = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
    except (AttributeError, ValueError) as exc:
        raise ValueError("generated_at_invalid") from exc
    if timestamp.tzinfo is None:
        raise ValueError("generated_at_timezone_required")
    if not isinstance(evidence, list) or not isinstance(items, list):
        raise ValueError("evidence_and_items_must_be_arrays")
    evidence_ids = {row.get("evidence_id") for row in evidence if isinstance(row, dict)}
    normalized = []
    for item in items:
        if not isinstance(item, dict) or item.get("class") not in ALLOWED_CLASSES:
            raise ValueError("report_item_class_invalid")
        refs = item.get("evidence_refs")
        if not isinstance(refs, list) or not refs:
            raise ValueError("report_item_evidence_required")
        if any(ref not in evidence_ids for ref in refs):
            raise ValueError("report_item_evidence_reference_unknown")
        normalized.append({
            "class": item["class"],
            "statement": str(item.get("statement", "")),
            "evidence_refs": refs,
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "report_id": report_id,
        "generated_at": timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "policy_version": policy_version,
        "items": normalized,
        "owner_decision": None,
        "execution_authorized": False,
    }
