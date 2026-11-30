"""Deterministic, fail-closed policy checks for DGS MVP.

This module is deliberately side-effect free. It never executes the requested action.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

POLICY_VERSION = "0.1.0"
KNOWN_AGENTS = {
    "dgs-local": {"supervisor"},
    "auditor-local": {"independent_auditor"},
    "builder-local": {"execution_agent"},
}
ALLOWED_ACTIONS = {
    "registry.read": {"supervisor", "independent_auditor"},
    "evidence.read": {"supervisor", "independent_auditor", "execution_agent"},
    "report.create": {"supervisor"},
    "audit.request": {"supervisor"},
}
ALWAYS_FORBIDDEN = {
    "github.write", "github.merge", "github.settings.write",
    "registry.append", "registry.delete", "policy.write",
    "credential.issue", "credential.revoke", "deploy",
}


def _parse_utc(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("timestamp_missing")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp_timezone_missing")
    return parsed.astimezone(timezone.utc)


def evaluate(request: dict[str, Any], *, now: datetime | None = None) -> dict[str, Any]:
    """Evaluate a proposed action; return a decision and reason codes only."""
    if not isinstance(request, dict):
        return {"decision": "HOLD", "reason_codes": ["request_must_be_object"],
                "policy_version": POLICY_VERSION}
    reasons: list[str] = []
    action = request.get("action")
    agent = request.get("agent")
    task = request.get("task")
    refs = request.get("evidence_refs")
    policy_version = request.get("policy_version")
    if not isinstance(agent, dict):
        agent = {}
        reasons.append("agent_identity_malformed")
    if not isinstance(task, dict):
        task = {}
        reasons.append("task_contract_malformed")

    if policy_version != POLICY_VERSION:
        return {"decision": "HOLD", "reason_codes": ["unknown_policy_version"],
                "policy_version": POLICY_VERSION,
                "action": action if isinstance(action, str) else None}

    agent_id, role = agent.get("agent_id"), agent.get("role")
    if not isinstance(agent_id, str) or not isinstance(role, str):
        reasons.append("agent_identity_malformed")
    elif agent_id not in KNOWN_AGENTS or role not in KNOWN_AGENTS.get(agent_id, set()):
        reasons.append("unknown_or_mismatched_agent_identity")
    if agent.get("active") is not True:
        reasons.append("agent_inactive")
    tools = agent.get("tools")
    if not isinstance(tools, list) or not isinstance(action, str) or action not in tools:
        reasons.append("tool_not_allowlisted")

    if not isinstance(action, str):
        reasons.append("action_malformed")
    elif action in ALWAYS_FORBIDDEN:
        reasons.append("action_constitutionally_forbidden_for_agents")
    elif action not in ALLOWED_ACTIONS:
        reasons.append("unknown_action")
    elif not isinstance(role, str) or role not in ALLOWED_ACTIONS[action]:
        reasons.append("role_not_authorized_for_action")

    if not isinstance(task.get("task_id"), str) or not task.get("task_id"):
        reasons.append("task_id_missing")
    try:
        expiry = _parse_utc(task.get("expires_at"))
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            reasons.append("evaluation_clock_timezone_missing")
        elif expiry <= current.astimezone(timezone.utc):
            reasons.append("task_authorization_expired")
    except (ValueError, TypeError, OverflowError):
        reasons.append("task_expiry_invalid")

    if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
        reasons.append("evidence_provenance_missing")

    deny_codes = {
        "action_constitutionally_forbidden_for_agents", "unknown_action",
        "action_malformed", "role_not_authorized_for_action",
        "unknown_or_mismatched_agent_identity", "agent_identity_malformed",
        "agent_inactive", "tool_not_allowlisted",
    }
    decision = "DENY" if any(code in deny_codes for code in reasons) else ("HOLD" if reasons else "ALLOW")
    return {"decision": decision, "reason_codes": reasons or ["all_checks_passed"],
            "policy_version": POLICY_VERSION, "action": action if isinstance(action, str) else None,
            "agent_id": agent_id if isinstance(agent_id, str) else None,
            "task_id": task.get("task_id") if isinstance(task.get("task_id"), str) else None}


class EmergencyHold:
    """In-memory hold model. Not an authentication or distributed lock service."""

    def __init__(self) -> None:
        self.active = False
        self.hold_id: str | None = None
        self.reason: str | None = None

    def stop(self, *, hold_id: str, reason: str, actor_role: str) -> dict[str, Any]:
        if not isinstance(actor_role, str) or actor_role not in {"supervisor", "policy_engine", "human_owner"}:
            return {"decision": "DENY", "reason": "actor_cannot_request_hold"}
        if not isinstance(hold_id, str) or not hold_id.strip() or not isinstance(reason, str) or not reason.strip():
            return {"decision": "HOLD", "reason": "hold_metadata_missing"}
        self.active, self.hold_id, self.reason = True, hold_id, reason
        return {"decision": "HOLD", "hold_id": hold_id, "reason": reason}

    def resume(self, *, actor_role: str, decision_ref: str) -> dict[str, Any]:
        if actor_role != "human_owner" or not isinstance(decision_ref, str) or not decision_ref.strip():
            return {"decision": "DENY", "reason": "human_owner_decision_required"}
        self.active, self.hold_id, self.reason = False, None, None
        return {"decision": "ALLOW", "decision_ref": decision_ref}
