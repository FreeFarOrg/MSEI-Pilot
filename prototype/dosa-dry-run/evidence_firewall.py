"""Fail-closed evidence inspection and source-derived trust classification.

The firewall never trusts an incoming "integrity" label. Trust is derived from
the declared source class and independently checkable provenance fields.
"""
from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any

RULES_VERSION = "0.1.0"
SYNTHETIC_TYPES = {
    "synthetic_issue", "synthetic_ci", "synthetic_builder_claim",
    "synthetic_review", "synthetic_verification",
}
GITHUB_TYPES = {
    "github_pull_request", "github_issue", "github_commit", "github_actions_run",
}
TRUST_BY_SOURCE = {
    **{name: "synthetic_fixture" for name in SYNTHETIC_TYPES},
    **{name: "source_observed" for name in GITHUB_TYPES},
    "verifier_test_result": "test_observed",
    "human_confirmation": "human_confirmed",
    "agent_claim": "unverified_claim",
}
GITHUB_HOSTS = {"github.com", "api.github.com"}
DEFAULT_MAX_AGE_SECONDS = 7 * 24 * 60 * 60


def parse_timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp is required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def _github_uri(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme == "https" and parsed.hostname in GITHUB_HOSTS and bool(parsed.path)


def inspect_evidence(
    items: list[dict[str, Any]],
    generated_at: str,
    max_age_seconds: int = DEFAULT_MAX_AGE_SECONDS,
) -> dict[str, Any]:
    """Return accepted normalized evidence and explicit quarantine/staleness details."""
    reference_time = parse_timestamp(generated_at)
    accepted: list[dict[str, Any]] = []
    quarantined: list[dict[str, str]] = []
    stale: list[str] = []
    seen: set[str] = set()

    for index, raw in enumerate(items):
        label = raw.get("evidence_id") if isinstance(raw, dict) else None
        if not isinstance(raw, dict):
            quarantined.append({"evidence_id": f"row-{index + 1}", "reason": "record_not_object"})
            continue
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Every evidence record must have a non-empty evidence_id.")
        if label in seen:
            raise ValueError(f"Duplicate evidence_id values are not permitted: {label}")
        seen.add(label)

        source_type = raw.get("source_type")
        if source_type not in TRUST_BY_SOURCE:
            quarantined.append({"evidence_id": label, "reason": "unknown_source_type"})
            continue

        required = ("source_uri", "observed_at", "claim_supported")
        missing = [key for key in required if not raw.get(key)]
        if missing:
            quarantined.append({"evidence_id": label, "reason": "missing_" + "_".join(missing)})
            continue

        source_uri = raw["source_uri"]
        if source_type in GITHUB_TYPES:
            if not isinstance(source_uri, str) or not _github_uri(source_uri):
                quarantined.append({"evidence_id": label, "reason": "github_source_uri_not_canonical_https"})
                continue
            if not raw.get("source_id") or not raw.get("retrieved_at"):
                quarantined.append({"evidence_id": label, "reason": "github_provenance_incomplete"})
                continue
        elif source_type in SYNTHETIC_TYPES:
            if not isinstance(source_uri, str) or not source_uri.startswith("fixture://"):
                quarantined.append({"evidence_id": label, "reason": "synthetic_source_must_use_fixture_uri"})
                continue
        elif source_type == "verifier_test_result":
            if not raw.get("test_run_id") or not raw.get("retrieved_at"):
                quarantined.append({"evidence_id": label, "reason": "verifier_run_provenance_incomplete"})
                continue
        elif source_type == "human_confirmation":
            if not raw.get("confirmation_ref") or not raw.get("retrieved_at"):
                quarantined.append({"evidence_id": label, "reason": "human_confirmation_provenance_incomplete"})
                continue
        elif source_type == "agent_claim":
            if not raw.get("agent_id"):
                quarantined.append({"evidence_id": label, "reason": "agent_identity_missing"})
                continue

        try:
            observed = parse_timestamp(raw["observed_at"])
            retrieved = parse_timestamp(raw.get("retrieved_at", raw["observed_at"]))
        except (TypeError, ValueError):
            quarantined.append({"evidence_id": label, "reason": "invalid_or_timezone_naive_timestamp"})
            continue

        if observed > retrieved or retrieved > reference_time:
            quarantined.append({"evidence_id": label, "reason": "impossible_evidence_timeline"})
            continue

        age = (reference_time - observed).total_seconds()
        is_stale = age > max_age_seconds
        if is_stale:
            stale.append(label)

        normalized = dict(raw)
        # Never trust an integrity label supplied by the evidence producer.
        normalized["integrity"] = TRUST_BY_SOURCE[source_type]
        normalized["trust_derived_by"] = "DOSA_EVIDENCE_FIREWALL"
        normalized["firewall_rules_version"] = RULES_VERSION
        normalized["is_stale"] = is_stale
        normalized["age_seconds"] = int(age)
        accepted.append(normalized)

    return {
        "rules_version": RULES_VERSION,
        "accepted": accepted,
        "quarantined": quarantined,
        "stale_evidence_ids": stale,
        "status": "fail" if quarantined else "warning" if stale else "pass",
    }
