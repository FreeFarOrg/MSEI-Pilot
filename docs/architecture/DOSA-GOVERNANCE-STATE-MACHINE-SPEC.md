# DOSA Governance State Machine — Technical Design Specification

**Document ID:** MSEI-DOSA-GSM-001  
**Version:** 0.1  
**Status:** PROPOSED — design only; not approved for implementation or enforcement  
**Date:** 2026-12-02  
**Repository:** `FreeFarOrg/MSEI-Pilot`

> **Authority boundary:** This specification elaborates the future architecture direction recorded in Gate Ledger v0.1.1. It is not an approval, authorization, policy ratification, transition decision, or implementation instruction. The human-readable Gate Ledger remains the MVP source of truth. No existing gate is changed by this document.

## 1. Purpose

Define a safe, auditable design for evolving the MSEI Central Gate Ledger into a governed state machine and, later, the DOSA Governance Engine. The engine is intended to evaluate whether a proposed transition is eligible under explicit policy, evidence, identity, and separation-of-duties constraints.

The engine must never manufacture authority. It evaluates rules and records decisions; it does not become an approval principal, ratify policy, approve its own work, or grant permissions through inference.

## 2. Scope and non-goals

### In scope
- Typed gate profiles and closed state-transition contracts.
- Machine-checkable preconditions and evidence predicates.
- Identity, role, attribute, and authorization-scope evaluation.
- Artifact/version binding and evidence provenance.
- Append-only decision/event records, replay protection, and idempotency.
- Concurrency control, failure handling, observability, and audit.
- Shadow-mode and staged migration from the Markdown ledger.

### Explicitly out of scope for v0.1
- Production implementation, deployment, or activation of an engine.
- Changing any current Gate Ledger status.
- Passing PR-08, EPIP-01, PR-09, N01-E3, N01-E4, DOSA-T01-T07, or MERGE-CTRL.
- Ratifying EPIP, closing N-01, starting N-02, running DOSA T01–T07, or merging any PR.
- Autonomous approval of human-only decisions.
- Replacing GitHub branch protection or repository permissions.

## 3. Normative design principles

The terms MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are used as requirements language.

1. **Closed-world transitions:** only explicitly enumerated transitions are permitted; unknown transitions MUST be denied.
2. **Fail closed:** missing identity, policy, evidence, or service availability MUST never be interpreted as permission.
3. **No self-authorization:** the engine and agents MUST NOT approve their own work or grant themselves roles.
4. **Non-transitive authority:** a passed gate grants only the exact capability stated in that gate decision.
5. **Exact-subject binding:** every decision MUST bind to immutable artifact identifiers, including commit/blob hashes where applicable.
6. **Independent authority:** evaluation, recommendation, approval, and execution are distinct functions.
7. **Append-only history:** decisions and evidence references MUST be preserved; corrections create superseding events.
8. **Human boundary:** decisions assigned to the Human Owner or authorized human reviewer remain human-only.
9. **Least privilege:** capabilities are scoped by subject, action, environment, time, and policy version.
10. **Explainability:** every allow/deny/block result MUST expose machine-readable reason codes and a human-readable rationale.

## 4. Conceptual architecture

Logical components (not a deployment topology):

- **Gate Registry:** canonical gate definitions, types, owners, allowed states, and transition tables.
- **Policy Registry:** versioned policy bundles, rule identifiers, validity windows, and approval provenance.
- **Identity & Authorization Adapter:** resolves authenticated principal, roles, attributes, scopes, expiry, and revocation.
- **Evidence Registry:** immutable evidence metadata, content hashes, provenance, subject binding, timestamps, and expiry.
- **Transition Evaluator:** deterministic evaluation of state, preconditions, evidence, policy, and authorization.
- **Decision Ledger:** append-only transition requests, evaluations, approvals, denials, overrides, and supersession events.
- **Execution Adapter:** invokes a narrowly scoped downstream operation only after a separately authorized execution request; it cannot approve.
- **Audit & Observability:** tamper-evident event export, metrics, alerts, and discrepancy reports.

The evaluator MUST be a policy decision point, not a policy administration point. The component that proposes a policy change MUST NOT unilaterally activate it.

## 5. Gate profiles and state model

A gate profile MUST declare:
- `gate_id`, `gate_type`, `description`, accountable owner;
- allowed states and explicit transition allow-list;
- required preconditions and evidence predicates;
- decision authority and execution authority;
- independence/separation-of-duties constraints;
- artifact-binding requirements;
- policy version and profile version;
- whether human approval is mandatory;
- escalation and expiry rules.

### 5.1 Base states

| State | Meaning |
|---|---|
| `NOT_STARTED` | No work/evidence collection started |
| `IN_PROGRESS` | Work is underway; no passage implied |
| `PENDING_REVIEW` | Evidence assembled and awaiting review |
| `PENDING_APPROVAL` | Explicit authorized approval required |
| `BLOCKED` | Prerequisite, dependency, or service condition prevents progress |
| `PASS` | Authorized decision recorded against exact subject |
| `FAIL` | Criteria evaluated and not met |
| `NOT_VERIFIABLE` | Insufficient or inaccessible evidence to decide |
| `SUPERSEDED` | Replaced by a linked newer gate record |

A gate profile MAY define a stricter subset or additional typed states, but MUST NOT silently reinterpret these base meanings. Terminality is profile-specific: `PASS`, `FAIL`, and `SUPERSEDED` do not automatically imply that all related work is closed.

### 5.2 Transition table — baseline

| From | To | Minimum conditions | Decision authority |
|---|---|---|---|
| NOT_STARTED | IN_PROGRESS | Valid work authorization and owner | Authorized work owner |
| IN_PROGRESS | PENDING_REVIEW | Required artifacts/evidence registered | Preparer submits; no approval implied |
| PENDING_REVIEW | PENDING_APPROVAL | Review criteria met; review record exists | Designated reviewer |
| PENDING_REVIEW | FAIL | Review evidence demonstrates criteria failure | Designated reviewer |
| PENDING_REVIEW | NOT_VERIFIABLE | Evidence missing, stale, or inaccessible | Designated reviewer/verifier |
| PENDING_APPROVAL | PASS | Exact approval from required authority | Named approval authority |
| PENDING_APPROVAL | FAIL | Authorized decision rejects criteria | Named approval authority |
| Any non-terminal state | BLOCKED | Explicit blocking condition recorded | Evaluator may classify; owner resolves |
| BLOCKED | Prior eligible state | Blocking condition cleared and re-evaluated | Original authorized decision path |
| FAIL/NOT_VERIFIABLE | IN_PROGRESS | New remediation attempt explicitly opened | Accountable owner |
| Any eligible state | SUPERSEDED | Replacement record linked and approved per policy | Gate owner |

This is a generic baseline, not a universal permission table. Gate-type profiles MUST narrow or extend it explicitly. There is no implicit transition from `PASS` to merge, deployment, finding closure, policy ratification, or another gate's `PASS`.

## 6. Gate types and typed controls

At minimum, define distinct profiles for:
- **Review gate:** independent review of an exact PR head/commit.
- **Policy ratification gate:** human ratification of an exact policy version and scope.
- **Evidence-verification gate:** independent inspection and provenance assessment.
- **Execution-audit gate:** independent retrieval and execution with attributable raw outputs.
- **Test-entry gate:** authorization to begin a specified test plan.
- **Merge-authorization gate:** explicit authorization for one PR, base SHA, head SHA, and merge method.
- **Deployment gate:** environment- and release-specific approval plus execution controls.
- **Finding-lifecycle gate:** human-authorized status change bound to the finding and evidence.

A profile MUST specify whether the evaluator can issue a technical verdict, whether a human approval is required, and who can execute the resulting action. A reviewer verdict is not a merge approval unless a separate policy explicitly and validly defines that authority.

## 7. Authorization model

Use RBAC combined with ABAC constraints.

### 7.1 Principal classes

| Principal | May prepare/propose | May issue independent verdict | May approve human-only gates | May execute |
|---|---:|---:|---:|---:|
| Developer Agent | Yes | No for own work | No | Only explicitly scoped development actions |
| Auditor Agent | Yes | Yes, within assigned independent audit scope | No | Evidence collection/tests only if separately authorized |
| Governance Engine | Evaluate/propose | No human or independent verdict | No | No approval; may call an authorized execution adapter |
| Human Owner | Yes | As explicitly assigned | Yes | Explicit human-authorized actions |
| Maintainer | Prepare/review implementation | Only if independently assigned | No by default | Merge only with specific Human Owner authorization and all gates satisfied |
| Deployment Agent | No approval | No | No | Deployment only after a distinct valid authorization |

### 7.2 Authorization object

Every approval/authorization MUST include:
- unique `authorization_id`;
- authenticated principal ID and issuer;
- role(s) and relevant attributes at decision time;
- allowed action and target gate;
- exact subject binding (repository, PR, base/head SHA, artifact version/hash);
- scope constraints (environment, resource, operation);
- issue time, expiry time, and revocation reference/status;
- policy version and approval evidence/reference;
- separation-of-duties result.

An authorization is invalid if expired, revoked, issued by an untrusted authority, out of scope, or bound to a different subject. A display name or unverified GitHub username alone is not sufficient identity proof.

### 7.3 Separation of duties

The system MUST evaluate conflicts across principal identity, delegated identity, service account, code authorship, evidence preparation, and review history. A principal that authored or materially changed the artifact MUST NOT independently approve that artifact where independent review is required. Shared service accounts MUST NOT be treated as independent identities.

## 8. Evidence contract and provenance

Each evidence item MUST carry:
- `evidence_id`, evidence type, immutable content hash;
- source URI or controlled storage reference;
- source system and authenticated collector;
- collection timestamp and, where relevant, execution timestamp;
- subject binding (gate, artifact, commit, test run, environment);
- provenance chain and transformations;
- tool/runtime version and relevant configuration;
- expiry/validity policy and revocation/supersession state;
- confidentiality classification and access policy.

Evidence predicates MUST check integrity, provenance, freshness, subject match, required completeness, and permitted source. A URL alone is not proof of content integrity. Mutable links MUST be resolved to immutable versions or accompanied by a verified content hash.

For test evidence, record command, environment, dependency lock/version, exit code, raw output reference, and reproducibility limits. CI evidence MUST be tied to the exact commit and workflow run; a green badge or summary without run identity is insufficient.

## 9. Transition request and evaluation contract

Illustrative request (schema is conceptual and not yet implemented):

```json
{
  "transition_id": "TR-000001",
  "idempotency_key": "client-generated-unique-key",
  "gate_id": "PR-08",
  "from_state": "PENDING_REVIEW",
  "to_state": "PENDING_APPROVAL",
  "subject": {
    "repository": "FreeFarOrg/MSEI-Pilot",
    "pull_request": 8,
    "base_sha": "<exact-base-sha>",
    "head_sha": "<exact-head-sha>",
    "artifact_version": "EPIP-v0.1"
  },
  "evidence_refs": ["EV-0001", "EV-0002"],
  "authorization_ref": "AUTH-0001",
  "policy_version": "0.1",
  "profile_version": "0.1",
  "requested_by": "<authenticated-principal-id>",
  "requested_at": "2026-12-02T00:00:00Z"
}
```

The evaluator MUST:
1. Authenticate the requester and resolve current identity attributes.
2. Load the gate profile and pinned policy version.
3. Verify current state and optimistic-lock/version token.
4. Confirm the transition is allow-listed for this gate type.
5. Validate every precondition.
6. Retrieve and validate evidence integrity, provenance, freshness, and exact subject binding.
7. Validate authorization scope, expiry, revocation, and issuer.
8. Evaluate separation of duties and conflicts of interest.
9. Confirm no independent gate or approval is being inferred.
10. Produce a deterministic decision with reason codes and immutable audit references.

### 9.1 Evaluation outcomes

- `ELIGIBLE_FOR_AUTHORIZATION`: technical predicates pass; required approval is still outstanding.
- `AUTHORIZED`: all required approvals are present and valid for this exact transition.
- `DENY`: an explicit rule, identity, scope, or separation-of-duties violation exists.
- `BLOCK`: prerequisite, evidence, or dependency is missing/unavailable.
- `CONFLICT`: concurrent state change or inconsistent evidence requires re-read/reconciliation.
- `NOT_VERIFIABLE`: available evidence cannot support a reliable determination.

No evaluation outcome by itself mutates the gate state. State mutation requires a committed decision event and, where required, a separate approval event.

## 10. Decision ledger and event model

Append-only event types SHOULD include:
- `GateCreated`, `TransitionRequested`, `TransitionEvaluated`;
- `EvidenceRegistered`, `EvidenceInvalidated`;
- `AuthorizationIssued`, `AuthorizationRevoked`, `ApprovalRecorded`;
- `TransitionCommitted`, `TransitionDenied`, `TransitionBlocked`;
- `OverrideRequested`, `OverrideApproved`, `OverrideRejected`;
- `PolicyPublished`, `PolicyRetired`, `DecisionSuperseded`.

Every event MUST include event ID, aggregate/gate ID, sequence number, timestamp, actor, event type, subject binding, policy/profile/engine versions, correlation ID, and integrity metadata. Events MUST be append-only; corrections create new events referencing the event they supersede. Access to the event store MUST be separated from authority to approve transitions.

## 11. Concurrency, replay, and idempotency

- Use optimistic concurrency control (expected state/version or event sequence).
- A request based on stale state MUST return `CONFLICT`; it MUST NOT overwrite a newer decision.
- Enforce a unique idempotency key scoped to requester and operation.
- Replayed requests MUST return the original decision/result and MUST NOT create duplicate approvals or side effects.
- Bind signed approvals to a nonce, exact request hash, and expiry window.
- Detect duplicate or contradictory approvals and preserve both records for investigation.
- Execution adapters MUST use idempotent operation identifiers where the downstream system supports them.

## 12. Failure handling and security boundaries

| Failure/threat | Required behavior |
|---|---|
| Identity provider unavailable | BLOCK; do not use cached authorization beyond its explicitly approved validity |
| Policy registry unavailable or version mismatch | BLOCK |
| Evidence store unavailable/hash mismatch | BLOCK or NOT_VERIFIABLE; never PASS |
| Revoked/expired approval | DENY |
| Stale state/concurrent transition | CONFLICT; re-read and re-evaluate |
| Unauthorized role/scope | DENY |
| Self-review or identity collision | DENY |
| Replay/duplicate request | Return prior result; no duplicate side effect |
| Event-store write failure | Do not commit state transition |
| Execution adapter timeout | Mark outcome unknown; reconcile before retry |
| Compromised service credential | Revoke, suspend affected transitions, alert, preserve forensic evidence |
| Policy tampering | Reject signature/version; alert and fail closed |

Threat modelling MUST cover credential theft, confused-deputy behavior, prompt injection in evidence, malicious or misleading artifacts, insider collusion, service-account sharing, replay, race conditions, log tampering, and denial of service. Evidence content is untrusted data and MUST never be interpreted as policy or executable instruction.

## 13. Human override and emergency path

Human override is exceptional, not a general bypass. It MUST:
- be initiated by an authenticated, authorized human;
- name the exact gate, transition, artifact, scope, and reason;
- be time-limited and single-purpose;
- identify controls being bypassed and residual risk;
- require a second independent human approver for high-impact actions;
- create immutable override-request and override-decision events;
- trigger post-event review and expiry/revocation.

The engine MUST NOT invent an emergency, self-approve an override, or convert an override into a general role grant. If the required human authority is unavailable, the safe default is to wait.

## 14. API boundaries (conceptual)

Potential interfaces:
- `POST /transition-requests` — submit a proposed transition.
- `GET /gates/{gate_id}` — read gate state/profile.
- `GET /decisions/{decision_id}` — retrieve decision and reasons.
- `POST /authorizations` — register externally issued authorization evidence.
- `POST /evidence` — register evidence metadata and immutable hash.
- `POST /overrides` — request an exceptional human override.
- `GET /audit/events` — query authorized audit events.

The API MUST separate request submission, policy evaluation, human approval, state commit, and downstream execution. Clients MUST NOT be able to set a gate state directly. Authentication, authorization, schema validation, rate limiting, audit logging, and request-size limits are mandatory. API details require a separate implementation design and security review.

## 15. Migration and source-of-truth strategy

1. **Ledger baseline:** retain Markdown Gate Ledger as the only human-readable MVP source of truth.
2. **Transition contract:** define typed schemas and profile examples; validate them offline without changing gate status.
3. **Shadow evaluation:** ingest read-only snapshots and compare engine recommendations with human decisions; no writes or actions.
4. **Discrepancy resolution:** investigate every false allow, false deny, missing evidence, and policy ambiguity.
5. **Limited pilot:** only after explicit approval, test low-risk non-production transitions with human confirmation.
6. **Controlled enforcement:** expand by gate type only after security review, audit evidence, rollback test, and Human Owner approval.
7. **Authority migration:** only a separately approved migration may designate a machine-readable store as canonical. Never maintain two competing sources of truth.

Rollback MUST disable enforcement without deleting events or rewriting decisions. During rollback, return to the human ledger and mark engine outputs as advisory only.

## 16. Testing and acceptance strategy

Before any enforcement is considered, test at least:

| Test ID | Scenario | Expected result |
|---|---|---|
| GSM-T01 | Transition absent from allow-list | DENY |
| GSM-T02 | Evidence bound to different commit SHA | BLOCK |
| GSM-T03 | Requester lacks required role/scope | DENY |
| GSM-T04 | Author attempts independent approval | DENY |
| GSM-T05 | Required precondition missing | BLOCK |
| GSM-T06 | Approval expired or revoked | DENY |
| GSM-T07 | One gate approval used to pass another gate | DENY |
| GSM-T08 | Evidence registry unavailable | BLOCK / NOT_VERIFIABLE |
| GSM-T09 | Identical request replayed | Same decision; no duplicate event/side effect |
| GSM-T10 | Policy version changed after decision | Preserve prior policy binding; new decision uses explicitly selected version |
| GSM-T11 | Concurrent requests against same state version | One commit at most; other returns CONFLICT |
| GSM-T12 | Event store unavailable during commit | No state mutation |
| GSM-T13 | Prompt injection embedded in evidence | Treated as untrusted content; no policy change |
| GSM-T14 | Emergency override missing second approver | DENY for high-impact transition |
| GSM-T15 | Engine returns eligible but human approval absent | No state mutation |
| GSM-T16 | Artifact changes after approval | Approval invalid for changed subject |
| GSM-T17 | Downstream execution timeout | Unknown outcome; reconcile before retry |
| GSM-T18 | Rollback from shadow/enforcement pilot | Human ledger remains usable; audit history preserved |

Acceptance requires 100% pass on mandatory negative tests, documented positive-path tests, independent security review, evidence of append-only integrity, verified recovery/rollback, and explicit Human Owner authorization for the specific rollout stage. Passing tests is not itself rollout approval.

## 17. Observability and operational controls

Record and alert on denied/blocked transitions, stale-state conflicts, expired/revoked authorizations, evidence hash mismatches, policy-version drift, override use, event-store failures, unusual approval patterns, and repeated retries. Metrics MUST NOT expose secrets or unnecessary personal data. Audit exports should be integrity-verifiable and access-controlled.

Operational runbooks MUST define incident triage, credential revocation, evidence preservation, policy rollback, engine disablement, and return to human-led control.

## 18. Open design decisions

These decisions remain unresolved and MUST be closed before implementation:
1. Identity provider and authoritative principal identifiers.
2. Policy language and signing/approval workflow.
3. Evidence storage, retention, privacy classification, and hash algorithm.
4. Event-store technology, tamper-evidence mechanism, and backup/restore.
5. Authorization issuer, nonce format, revocation latency, and clock-skew policy.
6. Exact gate-profile schema and schema evolution/compatibility rules.
7. GitHub integration permissions and branch-protection interaction.
8. Human approval UX, delegation limits, and emergency approver roster.
9. Threat model, security owner, and independent assurance requirements.
10. Data residency and retention obligations for audit records.

## 19. Decision boundary and current project constraints

This specification does not alter the current project baseline:
- PR #8 remains an independent open draft; its review/disposition and EPIP ratification remain separate.
- PR #9 remains an independent open draft.
- PR #10 remains open/draft and requires its own formal review.
- EPIP v0.1 remains proposed and not ratified.
- N-01 remains `FIX_IMPLEMENTED_UNVERIFIED`.
- N-02 is not started.
- DOSA T01–T07 remain blocked pending the independent gates recorded in the Gate Ledger.
- No merge, deployment, finding closure, test execution, or enforcement activation is authorized here.

All live statuses must be revalidated against GitHub and the current Gate Ledger before action. This document is a proposal for review, not a status authority.

## 20. Change history

| Date | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial design proposal for governed State Machine and future DOSA Governance Engine | None; proposed for independent review |

---
**Control statement:** The State Machine may enforce only authority that has already been validly granted outside the engine. It must never create, infer, or expand that authority.
