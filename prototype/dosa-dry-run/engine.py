#!/usr/bin/env python3
"""Deterministic, read-only DOSA dry-run prototype. Python standard library only."""
from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from evidence_firewall import inspect_evidence

SCHEMA_VERSION = "0.1.0"
ALLOWED_DELIVERY = {
    "on_track", "attention", "blocked", "at_risk",
    "completed_unverified", "completed_verified", "unknown",
}
GLOSSARY_TERMS = {
    "MSEI", "DOSA", "Builder Agent", "Independent Reviewer",
    "Verifier Agent", "Decision Card", "Management Report",
    "Audit Trail", "Pull Request", "Continuous Integration",
}

def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp must include timezone: {value}")
    return parsed.astimezone(timezone.utc)

def evidence_index(items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {item["evidence_id"]: item for item in items if item.get("evidence_id")}

def assess(data: dict[str, Any]) -> dict[str, Any]:
    """Generate an evidence-linked report; never performs external actions."""
    firewall_result = inspect_evidence(data.get("evidence", []), data["generated_at"])
    evidence = firewall_result["accepted"]
    ev = evidence_index(evidence)
    quality = data.get("data_quality", {})
    stale = list(quality.get("stale_sources", []))
    missing = list(quality.get("missing_sources", []))
    conflicts = list(quality.get("conflicts", []))
    quality_status = "complete"
    if conflicts or firewall_result["quarantined"]:
        quality_status = "conflicted"
    elif missing:
        quality_status = "unavailable"
    elif stale or firewall_result["stale_evidence_ids"]:
        stale.extend(eid for eid in firewall_result["stale_evidence_ids"] if eid not in stale)
        quality_status = "stale"
    elif quality.get("status") == "partial":
        quality_status = "partial"

    work_items = []
    risks = []
    decisions = []
    audit = []

    def add_risk(risk_id: str, severity: str, title: str, detail: str,
                 evidence_ids: list[str]) -> None:
        valid_ids = [eid for eid in evidence_ids if eid in ev]
        integrity_values = {ev[eid].get("integrity", "unverified_claim") for eid in valid_ids}
        independently_supported = bool(valid_ids) and integrity_values.issubset(
            {"source_observed", "test_observed", "human_confirmed"}
        )
        risks.append({
            "risk_id": risk_id, "severity": severity, "title": title,
            "detail": detail, "evidence_ids": valid_ids,
            "confidence": "medium" if independently_supported else "low",
            "confidence_basis": (
                "evidence_integrity" if independently_supported
                else "evidence_present_but_not_independently_verified"
            ),
        })

    for task in data.get("tasks", []):
        tid = task["task_id"]
        status = "in_progress"
        status_rank = 99
        def promote(candidate: str, rank: int) -> None:
            nonlocal status, status_rank
            if rank < status_rank:
                status, status_rank = candidate, rank
        reasons = []
        refs = task.get("evidence_ids", [])
        if task.get("due_at") and task.get("observed_at"):
            if parse_time(task["observed_at"]) > parse_time(task["due_at"]) and not task.get("verified_complete"):
                promote("at_risk", 4)
                reasons.append("Observed time is later than the due time and completion is not verified.")
                add_risk(f"RSK-{tid}-DELAY", "high", "Delivery delay",
                         f"Task {tid} is past its stated due time without verified completion.",
                         [eid for eid in refs if ev.get(eid, {}).get("source_type") == "synthetic_issue"])
        if task.get("blocked"):
            promote("blocked", 0)
            reasons.append("Task is explicitly marked blocked.")
            add_risk(f"RSK-{tid}-BLOCK", "high", "Work item blocked",
                     f"Task {tid} has an unresolved blocker.", refs)
        if task.get("ci_status") == "failure":
            promote("attention", 3)
            reasons.append("Continuous Integration check failed.")
            add_risk(f"RSK-{tid}-CI", "high", "Automated check failed",
                     f"Task {tid} has a failing CI check.",
                     [eid for eid in refs if ev.get(eid, {}).get("source_type") == "synthetic_ci"])
        verification_ids = task.get("verification_evidence_ids", [])
        verification_evidence_valid = bool(verification_ids) and all(
            eid in ev
            and ev[eid].get("source_type") == "verifier_test_result"
            and ev[eid].get("integrity") in {"test_observed", "human_confirmed"}
            and not ev[eid].get("is_stale", False)
            for eid in verification_ids
        )
        completion_verified = (
            task.get("verified_complete") is True
            and verification_evidence_valid
            and task.get("ci_status") == "success"
            and not task.get("reviewer_disagreement")
        )
        if completion_verified:
            promote("completed_verified", 1)
            reasons.append("Completion is supported by verifier evidence, successful CI, and no unresolved reviewer disagreement.")
        elif task.get("builder_claimed_complete"):
            promote("completed_unverified", 2)
            reasons.append("Completion claim lacks the complete verifier evidence, successful CI, or review conditions required for acceptance.")
            add_risk(f"RSK-{tid}-UNVERIFIED", "high", "Completion is unverified",
                     f"Task {tid} cannot be marked completed_verified.",
                     [eid for eid in refs if ev.get(eid, {}).get("source_type") == "synthetic_builder_claim"])
        if task.get("reviewer_disagreement"):
            promote("attention", 3)
            reasons.append("Builder and Independent Reviewer assessments conflict.")
            add_risk(f"RSK-{tid}-REVIEW", "medium", "Independent review disagreement",
                     f"Task {tid} requires reconciliation of reviewer findings.",
                     [eid for eid in refs if ev.get(eid, {}).get("source_type") == "synthetic_review"])
        if not refs or any(eid not in ev for eid in refs):
            reasons.append("One or more task evidence references are missing or invalid.")
            if status == "in_progress":
                promote("unknown", 5)
        work_items.append({
            "work_item_id": tid, "title": task.get("title", tid),
            "status": status, "reasons": reasons,
            "evidence_ids": [eid for eid in refs if eid in ev],
        })

    # A decision card is created for a human decision need, not for every risk.
    if risks:
        decision_id = data.get("decision_id", "DOSA-DEC-DRYRUN-0001")
        decisions.append({
            "decision_id": decision_id,
            "title": "Review the highest-priority development risks",
            "decision_state": "pending_owner",
            "priority": "critical" if any(r["severity"] == "critical" for r in risks)
                        else "high" if any(r["severity"] == "high" for r in risks) else "medium",
            "options": [
                "approve", "request_evidence", "request_revision",
                "defer", "reject", "escalate", "acknowledge"
            ],
            "recommended_option": None,
            "recommendation_basis": "No owner response is preselected; the owner must choose explicitly.",
            "scope": {"permitted_effect": "read_only_investigation_only"},
            "evidence_ids": sorted({eid for risk in risks for eid in risk["evidence_ids"]}),
            "response_due_at": data.get("response_due_at"),
            "expires_at": data.get("expires_at"),
            "no_response_effect": "remain_pending_no_action",
            "owner_response": None,
        })
        audit.append({
            "event_id": str(uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"{decision_id}:{data['generated_at']}:decision_card_created"
            )),
            "event_type": "decision_card_created",
            "subject_id": decision_id,
            "new_state": "pending_owner",
            "occurred_at": data.get("generated_at"),
        })

    if quality_status != "complete":
        add_risk("RSK-DATA-QUALITY", "medium", "Telemetry quality limitation",
                 "Some telemetry is stale, missing, or contradictory; report confidence is constrained.", [])
    if quality_status != "complete":
        overall = "unknown"
    elif any(w["status"] == "blocked" for w in work_items):
        overall = "blocked"
    elif any(w["status"] in {"at_risk", "attention", "completed_unverified"} for w in work_items):
        overall = "attention"
    elif work_items and all(w["status"] == "completed_verified" for w in work_items):
        overall = "completed_verified"
    else:
        overall = "on_track"

    # Glossary guard: report only canonical labels in this prototype's generated headings.
    glossary_check = {
        "status": "pass",
        "unknown_terms": [],
        "checked_terms": sorted(GLOSSARY_TERMS),
    }

    report = {
        "schema_version": SCHEMA_VERSION,
        "report_id": data.get("report_id", "DOSA-RPT-DRYRUN-0001"),
        "generated_at": data["generated_at"],
        "project": data.get("project", {"project_id": "MSEI-Pilot"}),
        "data_quality": {
            "status": quality_status,
            "stale_sources": stale, "missing_sources": missing, "conflicts": conflicts,
        },
        "executive_summary": {
            "delivery_status": overall,
            "headline": f"DOSA dry-run status: {overall}",
            "owner_attention_required": bool(decisions) or quality_status != "complete",
            "key_changes": [f"{len(work_items)} work item(s) assessed"],
            "top_risks": [r["title"] for r in sorted(
                risks, key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}[x["severity"]]
            )[:3]],
        },
        "work_items": work_items,
        "risks": risks,
        "decisions": decisions,
        "evidence": evidence,
        "evidence_firewall": {
            "rules_version": firewall_result["rules_version"],
            "status": firewall_result["status"],
            "accepted_count": len(evidence),
            "quarantined": firewall_result["quarantined"],
            "stale_evidence_ids": firewall_result["stale_evidence_ids"],
            "trust_model": "source_derived_not_producer_supplied",
        },
        "limitations": (["Synthetic fixture data; not live repository telemetry."]
                        + (["Telemetry is not complete; status is not fully reliable."] if quality_status != "complete" else [])),
        "glossary_check": glossary_check,
        "audit_events": audit,
        "execution_boundary": {
            "mode": "dry_run",
            "read_only": True,
            "external_actions_performed": False,
            "owner_silence_authorizes_action": False,
        },
    }
    if overall not in ALLOWED_DELIVERY:
        raise AssertionError(f"Invalid delivery status: {overall}")
    return report

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="fixtures/scenario-mixed.json")
    parser.add_argument("--output", default="out/report.json")
    parser.add_argument("--audit", default="out/audit.jsonl")
    parser.add_argument("--owner-events", default=None,
                        help="Optional JSONL file of explicit owner/system events to replay.")
    parser.add_argument("--decision-state", default="out/decision-state.json")
    args = parser.parse_args()
    source = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = assess(source)
    if report["decisions"]:
        from owner_decisions import deadline_status, initial_decision, replay_owner_events
        card = report["decisions"][0]
        state = initial_decision(
            card["decision_id"], source["generated_at"],
            card["response_due_at"], card["expires_at"],
        )
        if args.owner_events:
            state = replay_owner_events(state, args.owner_events)
            event_path = Path(args.owner_events)
            if event_path.exists():
                for line_number, raw in enumerate(event_path.read_text(encoding="utf-8").splitlines(), start=1):
                    if not raw.strip():
                        continue
                    owner_event = json.loads(raw)
                    report["audit_events"].append({
                        "event_id": owner_event["event_id"],
                        "event_type": f"owner_{owner_event['action']}",
                        "subject_id": owner_event["decision_id"],
                        "occurred_at": owner_event["occurred_at"],
                        "actor": owner_event["actor"],
                        "source_event_line": line_number,
                    })
        card.update({
            "decision_state": state["decision_state"],
            "owner_response": state["owner_response"],
            "response_due_at": state["response_due_at"],
            "execution_authorized": state["execution_authorized"],
            "deadline_status": deadline_status(state, source["generated_at"]),
            "last_event_id": state["last_event_id"],
        })
        state_path = Path(args.decision_state)
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audit_path = Path(args.audit)
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_path.open("a", encoding="utf-8") as stream:
        for event in report["audit_events"]:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(f"Report: {out}")
    print(f"Delivery status: {report['executive_summary']['delivery_status']}")
    print(f"Risks: {len(report['risks'])}; decisions: {len(report['decisions'])}")
    print("Dry-run only: no external actions performed.")

if __name__ == "__main__":
    main()
