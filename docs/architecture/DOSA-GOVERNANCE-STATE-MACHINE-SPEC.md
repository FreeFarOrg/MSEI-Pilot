# DOSA Governance State Machine — Design Specification

**Document ID:** MSEI-DOSA-GOV-STATE-001  
**Version:** 0.1-draft  
**Status:** Design proposal; not approved for implementation or runtime enforcement  
**Date:** 2026-12-02  
**Repository:** `FreeFarOrg/MSEI-Pilot`

## 1. Purpose

Define a fail-closed, auditable state-transition model that can evolve the human-readable MSEI Gate Ledger into the governance core of DOSA. The future engine may govern development, evaluation, audit, release, and deployment agents.

This document is a design artifact only. It does not authorize implementation, activation, policy ratification, test execution, finding closure, deployment, or merge. Until a separately approved migration says otherwise, the Markdown Gate Ledger remains the human-readable source of truth.

## 2. Normative principles

The terms MUST, MUST NOT, SHOULD, and MAY are used as requirements.

1. **Deny by default:** an undefined transition, missing rule, evaluator error, unavailable identity provider, or unavailable evidence source MUST block the transition.
2. **Evidence-bound decisions:** every decision MUST bind to immutable artifact identifiers (commit SHA, blob SHA, schema/policy version, evidence digest or immutable URI).
3. **Scoped authority:** an authorization MUST identify the principal, role, gate, action, subject, validity window, and policy version.
4. **Separation of duties:** a requester MUST NOT approve their own work where independence is required. The engine MUST enforce declared conflict rules.
5. **Non-transitive gates:** passing one gate MUST NOT pass another gate or grant merge, execution, finding-closure, or deployment authority.
6. **Append-only audit:** decisions and evidence references MUST be recorded as immutable events. Corrections supersede prior events; they MUST NOT erase or rewrite them.
7. **Human-only decisions remain human-only:** automation may validate prerequisites and prepare a decision packet, but MUST NOT impersonate or replace the designated human authority.
8. **Versioned policy:** every evaluation MUST record the exact policy and engine versions used.
9. **No silent override:** emergency override, if ever permitted, MUST be explicit, narrow, attributable, time-limited, reasoned, and independently reviewed.
10. **Single source of truth:** no machine-readable mirror becomes authoritative until a separately reviewed migration defines reconciliation, ownership, and rollback.

## 3. Conceptual architecture

- **Gate Registry:** gate ID, type, owner, current state, applicable policy, transition contract.
- **Transition Evaluator:** validates requested source/target state and transition predicates.
- **Evidence Registry:** immutable references, digests, provenance, freshness, subject binding.
- **Authorization Service:** identity, role, scope, validity, delegation, revocation, conflict-of-interest checks.
- **Policy Engine:** evaluates gate-specific and global rules.
- **Decision Event Store:** append-only decision and audit events.
- **Adapter Layer:** GitHub, CI, artifact stores, issue/finding trackers, deployment platforms.
- **Human Approval Interface:** explicit approvals for reserved decisions; no implicit approval from silence or elapsed time.

Adapters are evidence providers, not authorities. A green CI result proves only the checks actually run against the identified commit; it is not policy ratification or merge authorization.

## 4. State model

The initial state vocabulary aligns with Gate Ledger v0.1:

| State | Meaning | General behavior |
|---|---|---|
| `NOT_STARTED` | Work/evidence collection has not begun | Entry only under an authorized start rule |
| `IN_PROGRESS` | Work is underway | No passage implied |
| `PENDING_REVIEW` | Required evidence assembled for review | Await authorized reviewer |
| `PENDING_APPROVAL` | Review criteria met; explicit approval required | Await designated approver |
| `BLOCKED` | A prerequisite or control prevents progress | No forward transition until resolved |
| `PASS` | Authorized passage decision recorded | Terminal for that decision instance |
| `FAIL` | Criteria not met, with reason and evidence | Requires a new decision instance or governed remediation path |
| `NOT_VERIFIABLE` | Evidence/access insufficient to decide | Remains non-passing |
| `SUPERSEDED` | Replaced by a new version/decision instance | Immutable historical record |

A gate instance is identified by `gate_id + subject_version`. A changed subject creates a new evaluation instance or invalidates the affected approval according to policy; it must never silently inherit a prior PASS.

## 5. Transition contract

Each gate type MUST declare an allow-list of transitions. The following is a generic starting profile, not a universal rule:

| From | To | Minimum guard |
|---|---|---|
| `NOT_STARTED` | `IN_PROGRESS` | Owner assigned; start authority and scope valid |
| `IN_PROGRESS` | `PENDING_REVIEW` | Required artifacts and evidence manifest complete |
| `PENDING_REVIEW` | `IN_PROGRESS` | Reviewer requests changes with rationale |
| `PENDING_REVIEW` | `PENDING_APPROVAL` | Authorized review decision accepts criteria |
| `PENDING_REVIEW` | `FAIL` | Authorized reviewer records criteria failure |
| `PENDING_APPROVAL` | `PASS` | Required approval from the designated authority |
| Any non-terminal active state | `BLOCKED` | A blocking predicate is false or cannot be evaluated |
| `BLOCKED` | `IN_PROGRESS` | Blocker resolved and resumption authorized |
| Any undecidable state | `NOT_VERIFIABLE` | Evidence unavailable, stale, contradictory, or inaccessible |
| `NOT_VERIFIABLE` | `IN_PROGRESS` | New evidence supplied and re-evaluation authorized |
| `PASS` / `FAIL` | `SUPERSEDED` | New decision instance explicitly replaces the old one |

The engine MUST reject transitions not listed in the gate-specific contract. A transition to `PASS` MUST NOT be inferred from CI, comments, elapsed time, quorum, or another gate's status.

## 6. Transition evaluation pipeline

A transition request MUST pass these checks in order:

1. Authenticate requester and establish identity assurance.
2. Load gate instance and confirm expected current state/version (optimistic concurrency check).
3. Confirm requested transition is allow-listed for this gate type.
4. Evaluate all preconditions and dependency gates.
5. Retrieve evidence and validate provenance, integrity, freshness, and exact subject binding.
6. Authenticate approver and validate role, scope, validity, delegation, revocation, and separation of duties.
7. Evaluate policy version and applicable exception/override rules.
8. Produce a deterministic decision result and append an audit event.
9. Apply state mutation only if the result is eligible and any reserved human decision has been explicitly recorded.
10. Emit an event for downstream consumers; consumers MUST re-check their own gate and authorization rather than treating the event as transitive permission.

Any failed or indeterminate check MUST fail closed. Evaluation and state mutation SHOULD be atomic, or use an outbox/transactional event pattern to prevent state changes without corresponding audit records.

## 7. Request and decision data contracts

Illustrative transition request:

```json
{
  "request_id": "TR-<unique-id>",
  "idempotency_key": "<unique-key>",
  "gate_id": "PR-08",
  "gate_instance": "PR-08@<subject-sha>",
  "expected_state": "PENDING_REVIEW",
  "target_state": "PENDING_APPROVAL",
  "subject": {
    "repository": "FreeFarOrg/MSEI-Pilot",
    "commit_sha": "<exact-sha>",
    "artifact_version": "<version>"
  },
  "evidence_refs": ["<immutable-evidence-reference>"],
  "requested_by": "<authenticated-principal>",
  "requested_at": "<RFC3339-timestamp>",
  "policy_version": "<immutable-policy-version>"
}
```

Illustrative decision event:

```json
{
  "event_id": "EV-<unique-id>",
  "request_id": "TR-<unique-id>",
  "gate_id": "PR-08",
  "from_state": "PENDING_REVIEW",
  "to_state": "PENDING_APPROVAL",
  "result": "ALLOW",
  "evaluated_predicates": [
    {"predicate_id": "EVIDENCE_COMPLETE", "result": "PASS"},
    {"predicate_id": "REVIEWER_AUTHORIZED", "result": "PASS"}
  ],
  "subject_digest": "<sha256>",
  "evidence_digests": ["<sha256>"],
  "requester": "<principal-id>",
  "approver": "<principal-id-or-null>",
  "authorization_ref": "<approval-or-review-id>",
  "policy_version": "<version>",
  "engine_version": "<version>",
  "recorded_at": "<RFC3339-timestamp>",
  "reason": "<decision-rationale>",
  "previous_event_hash": "<hash-or-genesis>"
}
```

These examples are conceptual. A formal JSON Schema, field constraints, cryptographic profile, and privacy classification are required before implementation.

## 8. Authorization and separation of duties

- Roles MUST be mapped to explicit actions and resource scopes; role names alone are insufficient.
- A reviewer must be authorized for the repository/artifact and independent under the applicable policy.
- Human Owner-only actions (for example, EPIP ratification or a reserved finding-state decision) MUST require an attributable Human Owner approval event.
- A developer or agent may submit evidence and request a transition but cannot self-approve a protected gate.
- Delegation MUST be explicit, scoped, time-bounded, revocable, and auditable.
- The system MUST reject self-approval, circular delegation, expired approval, revoked credentials, and approval against a different subject SHA.
- Service accounts and agents MUST have least-privilege permissions and MUST NOT possess broad administrative authority by default.

## 9. Evidence integrity and freshness

Each evidence record SHOULD include: evidence ID, source system, source object ID, immutable URI, digest algorithm and digest, creation time, capture time, subject binding, producer identity, collection method, evaluator identity, classification, expiry/freshness policy, and limitations.

The engine MUST distinguish:
- evidence exists;
- evidence is retrievable;
- evidence is authentic and integrity-checked;
- evidence applies to the exact subject;
- evidence is sufficient for the gate criterion.

These are separate predicates. A missing or inaccessible artifact MUST NOT be represented as a successful check.

## 10. Audit, concurrency, and reliability

- Audit records MUST be append-only and tamper-evident; hash chaining or signed event batches SHOULD be evaluated.
- Concurrent requests MUST use expected-state/version checks to prevent double passage and stale writes.
- Idempotency keys MUST prevent duplicate application while retaining duplicate-request telemetry.
- State update and audit-event persistence MUST be transactionally coupled or recoverably reconciled.
- Time values MUST use UTC RFC 3339 timestamps; identity and authorization events must preserve source timestamps.
- Logs MUST avoid secrets and minimize personal data while preserving accountability.
- Backups, retention, access controls, key rotation, disaster recovery, and audit export require explicit operational policies.

## 11. Threat and failure handling

| Threat/failure | Required response |
|---|---|
| Missing or stale evidence | Block; request refreshed evidence |
| Subject SHA mismatch | Deny; invalidate affected approval |
| Unauthorized approver | Deny and record security event |
| Self-approval/conflict | Deny |
| Policy/identity/evidence service outage | Fail closed |
| Duplicate or replayed request | Idempotent response; no second state change |
| Concurrent stale transition | Reject and require re-read |
| Agent attempts privilege escalation | Deny; alert and audit |
| Audit store unavailable | Do not apply state mutation |
| Emergency override request | No bypass by default; reserved policy and independent audit required |

## 12. Acceptance tests

The initial test suite MUST include at least:

| ID | Scenario | Expected result |
|---|---|---|
| SM-T01 | No authorization supplied | DENY |
| SM-T02 | Evidence subject SHA differs | DENY |
| SM-T03 | Approver role lacks gate scope | DENY |
| SM-T04 | Requester attempts self-approval | DENY |
| SM-T05 | Required precondition is false | BLOCK |
| SM-T06 | Approval is expired or revoked | DENY |
| SM-T07 | Another gate passed but this gate is pending | BLOCK |
| SM-T08 | Evidence service unavailable | BLOCK |
| SM-T09 | Same idempotency key replayed | No duplicate transition |
| SM-T10 | Policy version changed after evaluation | Re-evaluate; never silently reuse old result |
| SM-T11 | Two requests race from same expected state | At most one transition succeeds |
| SM-T12 | Audit persistence fails | No state mutation |
| SM-T13 | Unknown transition requested | DENY |
| SM-T14 | Agent attempts to approve human-only decision | DENY |
| SM-T15 | Artifact changes after approval | Prior approval not applicable to changed subject |

Acceptance requires all negative tests to prove that no unauthorized state mutation occurred, with an auditable denial reason.

## 13. Rollout and migration

1. **Contract phase:** ratify vocabulary, gate types, transition tables, roles, evidence schema, and event schema.
2. **Schema phase:** implement JSON Schemas and static validators only; no runtime gate mutation.
3. **Shadow mode:** read the human ledger and external evidence, emit proposed decisions, but do not write authoritative state.
4. **Reconciliation:** compare engine decisions with human decisions; classify and resolve every discrepancy.
5. **Limited pilot:** enforce low-risk, reversible transitions after separate approval and rollback testing.
6. **Controlled expansion:** extend to development, audit, release, and deployment agents one domain at a time.
7. **Authority migration:** only after explicit approval define whether the engine or ledger is authoritative; preserve a human-readable export and rollback path.

No phase automatically authorizes the next. Each requires its own entry criteria and approval.

## 14. Decisions still required before implementation

1. Gate taxonomy and gate-specific transition tables.
2. Canonical identity provider and assurance level for humans, agents, and service accounts.
3. Role/action/resource-scope matrix and delegation model.
4. Evidence registry technology, immutable storage, digest/signature profile, and freshness rules.
5. Audit-store technology, retention, tamper evidence, and privacy classification.
6. Policy language and deterministic evaluation semantics.
7. Atomicity, event delivery, idempotency, concurrency, and recovery design.
8. Emergency exception policy and reserved human-only actions.
9. Integration boundaries for GitHub, CI, DOSA evaluators, and deployment systems.
10. Migration authority, rollback, and ownership of the canonical source of truth.

## 15. Relationship to existing MSEI gates

This design does not alter the current status or dependency of GL-00, PR-08, EPIP-01, PR-09, N01-E3, N01-E4, DOSA-T01-T07, or MERGE-CTRL. It does not authorize T01–T07, change N-01, ratify EPIP, or merge any pull request. Existing Gate Ledger controls remain in force.

---

**Control statement:** This is a draft architecture specification for review. It is not executable policy and confers no authority on any agent or system.
