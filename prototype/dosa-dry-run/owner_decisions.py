"""Deterministic owner-decision lifecycle. No external actions are executed."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATES = {
    "pending_owner", "deferred", "evidence_requested", "revision_requested",
    "approved", "rejected", "expired", "escalated", "acknowledged",
}
TERMINAL = {"approved", "rejected", "expired", "acknowledged"}
OWNER_ACTIONS = {
    "approve": "approved",
    "reject": "rejected",
    "defer": "deferred",
    "request_evidence": "evidence_requested",
    "request_revision": "revision_requested",
    "escalate": "escalated",
    "acknowledge": "acknowledged",
}


def _time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("All event timestamps must include a timezone.")
    return parsed.astimezone(timezone.utc)


def initial_decision(decision_id: str, created_at: str, response_due_at: str,
                     expires_at: str, allowed_scope: str = "read_only_investigation_only") -> dict[str, Any]:
    if not decision_id.strip():
        raise ValueError("decision_id is required.")
    created, due, expiry = map(_time, (created_at, response_due_at, expires_at))
    if not created < due <= expiry:
        raise ValueError("Require created_at < response_due_at <= expires_at.")
    return {
        "decision_id": decision_id,
        "decision_state": "pending_owner",
        "created_at": created_at,
        "response_due_at": response_due_at,
        "expires_at": expires_at,
        "allowed_scope": allowed_scope,
        "owner_response": None,
        "last_event_id": None,
        "last_event_at": created_at,
        "applied_event_ids": [],
        "response_overdue": False,
        "no_response_effect": "remain_pending_no_action",
        "execution_authorized": False,
    }


def apply_owner_event(decision: dict[str, Any], event: dict[str, Any]) -> dict[str, Any]:
    """Apply one owner/system lifecycle event; duplicate event IDs are idempotent."""
    required = ("event_id", "decision_id", "actor", "action", "occurred_at")
    if any(not event.get(key) for key in required):
        raise ValueError("Event requires event_id, decision_id, actor, action, and occurred_at.")
    if event["decision_id"] != decision["decision_id"]:
        raise ValueError("Event decision_id does not match the target decision.")
    occurred = _time(event["occurred_at"])
    if occurred < _time(decision["created_at"]):
        raise ValueError("Event cannot occur before decision creation.")
    if event["event_id"] in decision.get("applied_event_ids", []):
        return dict(decision)
    if occurred < _time(decision.get("last_event_at", decision["created_at"])):
        raise ValueError("Event timestamp cannot move backwards.")
    if decision["decision_state"] in TERMINAL:
        raise ValueError(f"Decision is terminal: {decision['decision_state']}.")

    result = dict(decision)
    # Expiry is a system transition. A late owner response cannot revive it.
    if occurred >= _time(decision["expires_at"]):
        if event["actor"] != "system" or event["action"] != "expire":
            result["decision_state"] = "expired"
            result["owner_response"] = None
            result["last_event_id"] = f"SYS-EXPIRE-{decision['decision_id']}-{decision['expires_at']}"
            result["last_event_at"] = event["occurred_at"]
            result["applied_event_ids"] = list(decision.get("applied_event_ids", [])) + [result["last_event_id"], event["event_id"]]
            result["execution_authorized"] = False
            return result
        if event["action"] != "expire":
            raise ValueError("At expiry, only the system expire event is valid.")
        result["decision_state"] = "expired"
        result["last_event_id"] = event["event_id"]
        result["last_event_at"] = event["occurred_at"]
        result["applied_event_ids"] = list(decision.get("applied_event_ids", [])) + [event["event_id"]]
        result["execution_authorized"] = False
        return result

    if event["actor"] == "owner":
        action = event["action"]
        if action not in OWNER_ACTIONS:
            raise ValueError(f"Unsupported owner action: {action}.")
        if action == "defer":
            new_due = event.get("new_response_due_at")
            if not new_due:
                raise ValueError("Defer requires new_response_due_at.")
            if not occurred < _time(new_due) <= _time(decision["expires_at"]):
                raise ValueError("Deferred deadline must be after the event and no later than expiry.")
            result["response_due_at"] = new_due
        if action in {"request_evidence", "request_revision"} and not event.get("reason"):
            raise ValueError(f"{action} requires a reason.")
        if action == "reject" and not event.get("reason"):
            raise ValueError("reject requires a reason.")
        result["decision_state"] = OWNER_ACTIONS[action]
        result["owner_response"] = {
            "action": action,
            "actor": "owner",
            "occurred_at": event["occurred_at"],
            "reason": event.get("reason"),
            "selected_option": event.get("selected_option"),
        }
    elif event["actor"] == "system" and event["action"] == "expire":
        if occurred < _time(decision["expires_at"]):
            raise ValueError("System cannot expire a decision before expires_at.")
        result["decision_state"] = "expired"
        result["owner_response"] = None
    else:
        raise ValueError("Only the owner may decide; system may only expire.")
    result["last_event_id"] = event["event_id"]
    result["last_event_at"] = event["occurred_at"]
    result["applied_event_ids"] = list(decision.get("applied_event_ids", [])) + [event["event_id"]]
    result["response_overdue"] = occurred > _time(result["response_due_at"])
    # Owner approval authorizes only the explicitly bounded scope, never an action.
    result["execution_authorized"] = False
    result["authorization_note"] = (
        "Owner approved the stated scope for a human-supervised workflow; "
        "this state machine does not execute or grant technical permissions."
        if result["decision_state"] == "approved" else
        "No execution authority is granted by this state machine."
    )
    return result


def deadline_status(decision: dict[str, Any], now: str) -> dict[str, bool]:
    """Report overdue/expiry conditions without silently changing the decision state."""
    current = _time(now)
    return {
        "response_overdue": current > _time(decision["response_due_at"]),
        "expiry_due": current >= _time(decision["expires_at"]),
        "still_pending": decision["decision_state"] not in TERMINAL,
    }


def append_audit_event(path: str | Path, event: dict[str, Any]) -> None:
    """Append one JSONL event. This is append-only by application convention, not tamper-proof."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")


def replay_owner_events(decision: dict[str, Any], path: str | Path) -> dict[str, Any]:
    """Rebuild decision state from a JSONL event log; rejects malformed or cross-decision records."""
    target = Path(path)
    state = dict(decision)
    seen_in_log: set[str] = set()
    if not target.exists():
        return state
    for line_number, raw in enumerate(target.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            event = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL event at line {line_number}: {exc.msg}") from exc
        if not isinstance(event, dict):
            raise ValueError(f"Event at line {line_number} must be a JSON object.")
        event_id = event.get("event_id")
        if not event_id:
            raise ValueError(f"Event at line {line_number} has no event_id.")
        if event_id in seen_in_log:
            raise ValueError(f"Duplicate event_id in event log at line {line_number}: {event_id}")
        seen_in_log.add(event_id)
        state = apply_owner_event(state, event)
    return state
