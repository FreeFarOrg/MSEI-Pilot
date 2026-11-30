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
    if not isinstance(generated_at, str):
        raise ValueError("generated_at_invalid")
    try:
        timestamp = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("generated_at_invalid") from exc
    if timestamp.tzinfo is None:
        raise ValueError("generated_at_timezone_required")
    if not isinstance(policy_version, str) or not policy_version.strip():
        raise ValueError("policy_version_required")
    if not isinstance(evidence, list) or not isinstance(items, list):
        raise ValueError("evidence_and_items_must_be_arrays")

    evidence_ids: set[str] = set()
    for row in evidence:
        if not isinstance(row, dict):
            raise ValueError("evidence_record_must_be_object")
        evidence_id = row.get("evidence_id")
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            raise ValueError("evidence_id_invalid")
        if evidence_id in evidence_ids:
            raise ValueError("evidence_id_duplicate")
        evidence_ids.add(evidence_id)

    normalized = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("class"), str) or item.get("class") not in ALLOWED_CLASSES:
            raise ValueError("report_item_class_invalid")
        statement = item.get("statement")
        if not isinstance(statement, str) or not statement.strip():
            raise ValueError("report_item_statement_required")
        refs = item.get("evidence_refs")
        if not isinstance(refs, list) or not refs:
            raise ValueError("report_item_evidence_required")
        if any(not isinstance(ref, str) or ref not in evidence_ids for ref in refs):
            raise ValueError("report_item_evidence_reference_unknown")
        normalized.append({
            "class": item["class"],
            "statement": statement,
            "evidence_refs": list(refs),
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
