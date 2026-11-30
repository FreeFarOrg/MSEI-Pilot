"""Read-only GitHub payload adapter.

This module transforms snapshots obtained through an authorized GET-only
GitHub connector into evidence envelopes. It performs no network requests,
stores no credentials, and exposes no write operation.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

ALLOWED_KINDS = {"pull_request", "issue", "commit", "workflow_run"}
ALLOWED_HOSTS = {"api.github.com", "github.com"}


def validate_read_only_request(method: str, url: str) -> None:
    """Policy-check a GitHub read request; this prototype deliberately supports GET only."""
    if method.upper() != "GET":
        raise ValueError("GitHub adapter is read-only: only GET is permitted.")
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Only HTTPS github.com or api.github.com URLs are permitted.")
    if parsed.hostname == "api.github.com":
        allowed_segments = ("/repos/",)
        allowed_resources = ("/pulls", "/issues", "/commits", "/actions/runs", "/branches")
        if not parsed.path.startswith(allowed_segments) or not any(
            resource in parsed.path for resource in allowed_resources
        ):
            raise ValueError("GitHub API path is outside the read-only resource allowlist.")


def _required(payload: dict[str, Any], key: str) -> Any:
    value = payload.get(key)
    if value is None or value == "":
        raise ValueError(f"GitHub payload is missing required field: {key}")
    return value


def normalize_github_payload(
    kind: str, payload: dict[str, Any], retrieved_at: str
) -> dict[str, Any]:
    """Normalize one GitHub API payload into source-observed evidence."""
    if kind not in ALLOWED_KINDS:
        raise ValueError(f"Unsupported GitHub resource kind: {kind}")
    if not isinstance(payload, dict):
        raise ValueError("GitHub payload must be a JSON object.")

    retrieved = datetime.fromisoformat(retrieved_at.replace("Z", "+00:00"))
    if retrieved.tzinfo is None:
        raise ValueError("retrieved_at must include a timezone.")
    retrieved_at = retrieved.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    if kind == "pull_request":
        number = _required(payload, "number")
        uri = _required(payload, "html_url")
        observed = _required(payload, "updated_at")
        head = payload.get("head") or {}
        head_sha = head.get("sha")
        source_id = f"pull/{number}"
        claim = f"GitHub records pull request #{number} with state {payload.get('state', 'unknown')}."
        value = {
            "number": number, "state": payload.get("state"),
            "draft": payload.get("draft"), "merged": payload.get("merged"),
            "head_sha": head_sha, "base_ref": (payload.get("base") or {}).get("ref"),
        }
        revision = head_sha
        source_type = "github_pull_request"
    elif kind == "issue":
        number = _required(payload, "number")
        uri = _required(payload, "html_url")
        observed = _required(payload, "updated_at")
        source_id = f"issue/{number}"
        claim = f"GitHub records issue #{number} with state {payload.get('state', 'unknown')}."
        value = {"number": number, "state": payload.get("state"), "title": payload.get("title")}
        revision = None
        source_type = "github_issue"
    elif kind == "commit":
        uri = _required(payload, "html_url")
        revision = _required(payload, "sha")
        commit = payload.get("commit") or {}
        observed = ((commit.get("committer") or {}).get("date")
                    or (commit.get("author") or {}).get("date"))
        if not observed:
            raise ValueError("GitHub commit payload has no author/committer date.")
        source_id = f"commit/{revision}"
        claim = "GitHub records the referenced commit and its metadata."
        value = {"sha": revision, "message": (commit.get("message") or "").splitlines()[0]}
        source_type = "github_commit"
    else:
        run_id = _required(payload, "id")
        uri = _required(payload, "html_url")
        observed = _required(payload, "updated_at")
        revision = payload.get("head_sha")
        source_id = f"actions/runs/{run_id}"
        claim = f"GitHub Actions run {run_id} has status {payload.get('status')} and conclusion {payload.get('conclusion')}."
        value = {
            "run_id": run_id, "status": payload.get("status"),
            "conclusion": payload.get("conclusion"), "head_sha": revision,
            "event": payload.get("event"),
        }
        source_type = "github_actions_run"

    parsed_uri = urlparse(uri)
    if parsed_uri.scheme != "https" or parsed_uri.hostname not in ALLOWED_HOSTS:
        raise ValueError("GitHub payload html_url must be a canonical HTTPS GitHub URL.")

    return {
        "evidence_id": f"EVD-GH-{kind.upper()}-{str(source_id).replace('/', '-')}",
        "source_type": source_type,
        "source_uri": uri,
        "source_id": str(source_id),
        "source_revision": revision,
        "observed_at": observed,
        "retrieved_at": retrieved_at,
        "claim_supported": claim,
        "excerpt_or_value": value,
    }
