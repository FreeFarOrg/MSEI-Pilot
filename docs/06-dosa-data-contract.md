# DOSA — Data and Reporting Contract

**Status:** Draft for owner review  
**Version:** 0.1.0  
**Applies to:** DOSA dry-run prototype and later read-only GitHub adapter  
**Authority:** This contract defines data shape and decision boundaries; it does not grant operational permissions.

## 1. Purpose and design principles

The Development Operations Supervisor Agent (DOSA) observes development activity and produces evidence-linked management reports and bounded decision requests for the human owner.

The contract is governed by these rules:

1. **Read-only by default:** DOSA may read approved telemetry and prepare reports. It must not write to repositories or execute development actions.
2. **Evidence before conclusion:** every material status, risk, completion claim, and recommendation must point to one or more evidence records.
3. **Fact/inference separation:** observed facts, derived assessments, assumptions, and recommendations must be distinguishable.
4. **No silent consent:** no response, a late response, or an acknowledgement is never approval.
5. **Bounded decisions:** each owner decision applies to one proposal, one scope, and one validity period.
6. **Data minimization:** monitor project and workflow health, not personal communications or opaque individual productivity.
7. **Incomplete is a valid result:** missing, stale, or contradictory telemetry must be reported as a limitation, not silently inferred.

## 2. Core identifiers

| Identifier | Format | Meaning |
|---|---|---|
| `report_id` | `DOSA-RPT-YYYYMMDD-NNNN` | Unique report |
| `decision_id` | `DOSA-DEC-YYYYMMDD-NNNN` | Unique owner decision request |
| `risk_id` | `DOSA-RSK-YYYYMMDD-NNNN` | Unique risk |
| `work_item_id` | Source-native ID or stable MSEI ID | PR, issue, task, milestone, or handoff |
| `evidence_id` | `EVD-<source>-<stable-id>` | Evidence record |
| `event_id` | UUID | Append-only audit event |
| `correlation_id` | UUID | Connects related report, decision, and audit events |

IDs are immutable. Corrections create a new version or superseding event; they do not rewrite the historical record.

## 3. Report envelope

Every report must conform to this logical structure:

```json
{
  "schema_version": "1.0.0",
  "report_id": "DOSA-RPT-20261130-0001",
  "correlation_id": "uuid",
  "generated_at": "2026-11-30T02:00:00Z",
  "reporting_period": {
    "from": "2026-11-29T00:00:00Z",
    "to": "2026-11-30T00:00:00Z"
  },
  "project": {
    "project_id": "MSEI-Pilot",
    "repository": "FreeFarOrg/MSEI-Pilot",
    "default_branch": "main"
  },
  "data_quality": {
    "status": "complete",
    "last_successful_sync_at": "2026-11-30T01:55:00Z",
    "stale_sources": [],
    "missing_sources": [],
    "conflicts": []
  },
  "executive_summary": {
    "delivery_status": "attention",
    "headline": "One review is waiting for owner attention",
    "key_changes": [],
    "top_risks": [],
    "owner_attention_required": true
  },
  "work_items": [],
  "risks": [],
  "metrics": [],
  "decisions": [],
  "evidence": [],
  "limitations": [],
  "recommendations": []
}
```

The example is illustrative synthetic data, not a claim about current repository state.

### Required envelope fields

- `schema_version`: semantic version of this contract.
- `report_id`, `correlation_id`: stable identifiers.
- `generated_at`: UTC timestamp.
- `reporting_period`: explicit start and end in UTC.
- `project`: project and repository scope.
- `data_quality`: completeness and freshness assessment.
- `executive_summary`: short management-level interpretation.
- `evidence`: source records supporting claims.

A report missing a required field must fail validation or be explicitly marked `incomplete`.

## 4. Controlled vocabularies

### 4.1 Delivery status

- `on_track`: evidence indicates planned progress with no material unresolved blocker.
- `attention`: owner attention or corrective action may be needed.
- `blocked`: a dependency, failed gate, or unresolved issue prevents planned progress.
- `at_risk`: a credible risk threatens a milestone or acceptance criterion.
- `completed_unverified`: work is reported complete but required evidence or verification is absent.
- `completed_verified`: acceptance criteria and required checks have evidence of success.
- `unknown`: available telemetry is insufficient or contradictory.

DOSA must not label work `completed_verified` based only on a developer's self-report or a merged PR.

### 4.2 Work-item status

Use source-native status where possible and map to:
`planned`, `in_progress`, `in_review`, `blocked`, `awaiting_owner`, `completed_unverified`, `completed_verified`, `cancelled`, `unknown`.

### 4.3 Risk severity

- `critical`: immediate stop/escalation; potential severe security, data, or destructive impact.
- `high`: material threat; blocks approval or milestone until disposition.
- `medium`: meaningful issue requiring owner or team tracking.
- `low`: limited impact; record and monitor.

### 4.4 Confidence

Use `high`, `medium`, `low`, or `not_assessed`. Confidence is an assessment of evidence sufficiency, not a substitute for evidence.

### 4.5 Data quality

Use `complete`, `partial`, `stale`, `conflicted`, or `unavailable`.

## 5. Evidence record

Each material claim must reference evidence with this minimum shape:

```json
{
  "evidence_id": "EVD-github-pr-1",
  "source_type": "github_pull_request",
  "source_uri": "https://github.com/FreeFarOrg/MSEI-Pilot/pull/1",
  "observed_at": "2026-11-30T01:55:00Z",
  "source_updated_at": "2026-11-30T01:40:00Z",
  "claim_supported": "PR #1 is open and marked draft",
  "excerpt_or_value": {
    "state": "open",
    "draft": true
  },
  "integrity": "source_observed"
}
```

Do not store secrets, private tokens, unnecessary personal data, or full private conversations in evidence. Use a stable source link and the smallest useful excerpt.

Evidence integrity values:
- `source_observed`: directly returned by a source.
- `test_observed`: produced by an executed test/check.
- `human_confirmed`: explicitly confirmed by an identified human.
- `derived`: calculated from cited evidence; calculation method must be stated.
- `unverified_claim`: reported by a participant but not independently verified.

## 6. Decision card contract

Every request for owner action must be a separate decision card:

```json
{
  "decision_id": "DOSA-DEC-20261130-0001",
  "correlation_id": "uuid",
  "title": "Choose how to handle a blocked acceptance check",
  "requested_at": "2026-11-30T02:00:00Z",
  "response_due_at": "2026-12-01T02:00:00Z",
  "expires_at": "2026-12-03T02:00:00Z",
  "priority": "high",
  "decision_state": "pending_owner",
  "scope": {
    "work_item_ids": ["PR-1"],
    "permitted_effect": "authorize_investigation_only"
  },
  "evidence_ids": ["EVD-github-pr-1"],
  "context": "The required check has not produced a verified result.",
  "options": [
    {"key": "authorize_investigation", "label": "Authorize a bounded investigation"},
    {"key": "request_evidence", "label": "Request additional evidence"},
    {"key": "defer", "label": "Defer until a specified time"},
    {"key": "reject", "label": "Reject this proposal"}
  ],
  "recommended_option": "authorize_investigation",
  "recommendation_rationale": "A read-only investigation can clarify the failure without changing repository state.",
  "impact_if_no_response": "Remain pending; no action is authorized.",
  "owner_response": null
}
```

### Owner response options

- `approve`: approve only the explicitly bounded proposal.
- `reject`: reject the proposal.
- `request_revision`: ask DOSA to revise the proposal.
- `request_evidence`: request additional evidence.
- `defer`: postpone until a specified date or event.
- `authorize_investigation`: authorize a bounded investigation with no write action.
- `escalate`: route to a named human authority.
- `acknowledge`: confirm receipt only; this does not authorize action.

A response must include `decision_id`, `actor_id`, `response`, `responded_at`, and optional `rationale`. Approvals must also include the exact approved scope and expiry. A broad or ambiguous approval is invalid and must be clarified.

### Decision lifecycle

`draft` → `pending_owner` → one of:
`approved`, `rejected`, `revision_requested`, `evidence_requested`, `deferred`, `escalated`, `acknowledged`, `expired`, `withdrawn`.

- `acknowledged` is not an approval state.
- Expired decisions require a new decision card; they cannot be silently revived.
- A material change in scope or evidence invalidates the prior approval and requires renewed owner review.
- No response by the due date leaves the item pending or moves it to an overdue state; it never triggers execution.

## 7. Audit event

Record every report generation, source sync, decision creation, owner response, correction, expiry, and exception as an append-only event:

```json
{
  "event_id": "uuid",
  "correlation_id": "uuid",
  "event_type": "owner_decision_recorded",
  "occurred_at": "2026-11-30T02:10:00Z",
  "actor": {"type": "human", "actor_id": "owner"},
  "subject_id": "DOSA-DEC-20261130-0001",
  "previous_state": "pending_owner",
  "new_state": "acknowledged",
  "evidence_ids": [],
  "payload_version": "1.0.0"
}
```

Audit events must not contain credentials or unnecessary personal information. Corrections are new events with references to the superseded record.

## 8. Minimum management report layout

1. **Overall status:** one status, rationale, and data-freshness indicator.
2. **Since last report:** completed, changed, newly blocked, and newly at-risk work.
3. **Milestones:** next milestone, expected date if known, and variance evidence.
4. **Quality:** test/CI results, open review findings, and unverified completion claims.
5. **Risks:** top risks by severity, owner, evidence, and recommended response.
6. **Decisions needed:** decision cards, response deadline, and impact of waiting.
7. **Data limitations:** missing, stale, contradictory, or inaccessible sources.
8. **Next observation:** next reporting time or event trigger.

Avoid vanity metrics. Commit count, message count, raw hours online, and individual activity rankings are not valid proxies for developer productivity or delivery quality.

## 9. Initial GitHub read-only source allowlist

For the first connector, allow only the minimum read operations needed for:
- repository metadata and default branch;
- branch and commit metadata;
- Pull Request state, reviews, changed files, and checks;
- Issues and milestones;
- GitHub Actions workflow/check results.

Do not request repository administration, secrets, organization membership, write, merge, dispatch, deployment, or settings permissions for DOSA. Access to private discussions or personnel data is out of scope for the pilot.

## 10. Validation and acceptance criteria

The dry-run prototype is accepted only when:

- every report validates against the schema version;
- every material claim has at least one evidence reference or is marked unverified;
- source timestamps and freshness are visible;
- stale, missing, and conflicting telemetry are surfaced;
- decision IDs are unique and responses are scope-bound;
- acknowledgement is never interpreted as approval;
- overdue and expired decisions never trigger actions;
- audit history reconstructs report and decision state transitions;
- no write action is available in the prototype;
- seeded delay, failed test, reviewer disagreement, and unsupported completion claims are correctly represented.

## 11. Versioning

Use semantic versioning:
- MAJOR: incompatible field or lifecycle changes.
- MINOR: backward-compatible fields or options.
- PATCH: clarifications and non-breaking corrections.

Every report records its schema version. The glossary is the canonical source for names and abbreviations used in this contract.
