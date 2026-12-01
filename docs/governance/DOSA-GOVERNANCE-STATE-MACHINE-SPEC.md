# DOSA Governance State Machine — Architecture Specification

**Document ID:** MSEI-DOSA-GSM-001  
**Version:** 0.1.2  
**Status:** Draft architecture specification; not approved for implementation or runtime enforcement  
**Decision basis:** Human Owner acceptance of the future State Machine direction recorded in PR #10, comment #7327095279  
**Related control:** MSEI-GATE-LEDGER-001 v0.1 / v0.1.1  
**Repository:** `FreeFarOrg/MSEI-Pilot`

## 1. Purpose

This document specifies the target contract for evolving the human-readable MSEI Gate Ledger into a fail-closed Governance State Machine and, later, the DOSA Governance Engine.

The State Machine is intended to govern stage gates and controlled actions across development, evaluation, audit, and deployment workflows. It is not an autonomous approval agent. It evaluates whether a requested transition is permitted under an approved policy and whether the required evidence and authorization are present.

This specification is design-only. It does not authorize implementation, activation, policy enforcement, test execution, deployment, merge, EPIP ratification, or changes to N-01.

## 2. Normative principles

The following principles are mandatory design constraints:

1. **Deny by default:** an absent, unknown, ambiguous, stale, contradictory, or unverifiable condition denies the requested transition.
2. **Explicit transitions:** only transitions listed in a versioned transition policy may occur. No implicit or inferred transitions are allowed.
3. **Evidence-bound decisions:** every decision is bound to immutable artifact identifiers, versions or commit SHAs, evidence references, and evidence digests where available.
4. **Authority-bound decisions:** every approval is attributable to an authenticated principal whose authority covers the specific gate, action, scope, and subject.
5. **Separation of duties:** a principal or agent that produced or materially controlled evidence cannot approve that same evidence where independence is required.
6. **Non-transitive permissions:** passing one gate does not pass another gate or grant merge, deployment, finding-closure, or execution authority.
7. **Append-only audit:** decisions and transition attempts are recorded as events. Corrections supersede or append; they do not erase history.
8. **Human-only boundaries:** actions reserved to the Human Owner or another designated human authority cannot be delegated to an agent or inferred from a technical result.
9. **Fail-closed recovery:** service outage, policy evaluation error, identity uncertainty, or evidence-store failure blocks state-changing operations.
10. **Single source of truth:** during migration, the approved Markdown Gate Ledger remains the human-readable canonical record. A machine-readable projection must not become a competing authority.

The terms MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are used in their ordinary normative sense.

## 3. Scope and non-goals

### In scope

- Gate lifecycle state and transition control.
- Preconditions, dependency evaluation, and evidence binding.
- Identity, role, authority, and separation-of-duty checks.
- Decision event and audit record structure.
- Integration boundaries for GitHub, CI, evidence stores, and DOSA agents.
- Shadow-mode evaluation and controlled rollout.

### Explicitly out of scope for this version

- Production code or a running policy engine.
- Automatic GitHub merge, branch mutation, deployment, or release.
- Autonomous approval of policies, findings, or audit verdicts.
- Replacing the existing Gate Ledger before an approved migration.
- Changing PR #8, PR #9, PR #10, EPIP, N-01, or DOSA T01–T07 status.
- Defining the full DOSA evaluator methodology; that remains governed by its own approved specification and EPIP gate.

## 4. Conceptual model

| Concept | Definition |
|---|---|
| Gate | A uniquely identified control point with its own lifecycle, criteria, owner, and passage authority |
| State | The current lifecycle status of one gate instance |
| Transition | A requested, policy-governed change from one state to another |
| Preconditions | Conditions that must be true before a transition is eligible |
| Evidence | An artifact, test result, review, attestation, or record supporting a precondition |
| Principal | An authenticated human, service identity, or agent identity requesting or authorizing an action |
| Authority grant | A scoped permission allowing a principal to perform a defined decision/action |
| Decision | The policy engine's recorded outcome for a transition request |
| Decision event | An append-only record of the request, evaluation, authorization, outcome, and rationale |
| Policy version | The exact rule set used to evaluate a transition |

A gate is not merely a GitHub PR status. A PR can be one controlled object referenced by a gate, while review, ratification, finding closure, execution, merge, and deployment remain separate decisions.

## 5. State model

The initial state vocabulary reuses the Gate Ledger:

- `NOT_STARTED`
- `IN_PROGRESS`
- `PENDING_REVIEW`
- `PENDING_APPROVAL`
- `BLOCKED`
- `PASS`
- `FAIL`
- `NOT_VERIFIABLE`
- `SUPERSEDED`

### State semantics

| State | Meaning | Operational consequence |
|---|---|---|
| NOT_STARTED | No controlled work or evidence collection has begun | Only an authorized start transition may begin work |
| IN_PROGRESS | Work or evidence collection is active | No passage or downstream permission is implied |
| PENDING_REVIEW | Evidence package is assembled and awaiting the designated review | Review must be performed by an eligible reviewer |
| PENDING_APPROVAL | Required review/criteria are satisfied and an authorized decision is outstanding | Only the designated approval authority can decide |
| BLOCKED | One or more mandatory prerequisites are unmet or an explicit hold applies | All dependent actions are denied |
| PASS | Authorized passage decision recorded for the exact subject/version | Only the scoped permission explicitly granted by policy is available |
| FAIL | Authorized evaluation determined that criteria were not met | Remediation requires a separately authorized transition |
| NOT_VERIFIABLE | Evidence is insufficient to determine compliance | Must not be treated as PASS or as a substantive FAIL |
| SUPERSEDED | This gate instance or decision has been replaced by a new, explicitly linked instance | Terminal for the old instance; history remains readable |

A `PASS` is subject-bound, not universal or permanent. A material change to the subject, policy, evidence, or relevant dependency can invalidate reliance on that passage. Invalidation must be recorded as a new event; the original decision is never deleted.

### Gate state versus decision validity

The gate lifecycle state and the validity of a previously issued decision MUST be modelled as separate dimensions. This avoids silently rewriting a terminal `PASS` while still allowing downstream controls to stop relying on it.

The initial `decision_validity` vocabulary is:

- `VALID` — the decision remains usable within its exact scope.
- `SUSPENDED` — reliance is temporarily prohibited pending investigation or evidence refresh.
- `INVALIDATED` — the decision is no longer usable because a material subject, policy, evidence, or dependency condition changed.
- `EXPIRED` — the decision exceeded its approved validity/freshness period.
- `REVOKED` — the issuing authority or a competent authority explicitly withdrew the decision or underlying grant.

A decision-validity change is an append-only event linked to the original decision. It does not erase or rewrite the historical gate state. Any dependent gate MUST re-evaluate its own preconditions before relying on a decision whose validity is not `VALID`.

## 6. Transition contract

Every transition request MUST contain:

- Gate ID and gate instance ID.
- Current expected state and requested target state.
- Exact subject binding (commit SHA, document version/blob, release ID, or equivalent immutable identifier).
- Requesting principal and authenticated identity context.
- Declared action and purpose.
- Evidence references, digests, provenance, timestamps, and source identifiers.
- Required approval reference, if applicable.
- Idempotency key and request timestamp.
- Policy version requested or resolved by the engine.

The engine MUST compare the supplied expected state with the authoritative current state. If they differ, the request is rejected as a stale-state conflict; the caller must re-read and submit a new request.

### Initial allow-listed transition matrix

| From | To | Minimum preconditions | Required authority |
|---|---|---|---|
| NOT_STARTED | IN_PROGRESS | Gate exists; owner and scope assigned; entry criteria satisfied | Gate owner or explicitly delegated operator |
| IN_PROGRESS | PENDING_REVIEW | Required deliverables present; evidence package complete; subject pinned | Gate owner / preparer |
| PENDING_REVIEW | IN_PROGRESS | Review requests changes or identifies remediable gaps | Gate owner / preparer may resume work; reviewer disposition recorded |
| PENDING_REVIEW | PENDING_APPROVAL | Required review completed; review outcome supports approval consideration; mandatory checks satisfied | Workflow policy; reviewer must be eligible |
| PENDING_REVIEW | FAIL | Criteria failure established and documented | Authorized evaluator/reviewer |
| PENDING_REVIEW | NOT_VERIFIABLE | Evidence cannot support a reliable verdict | Authorized evaluator/reviewer |
| PENDING_APPROVAL | PASS | All gate criteria satisfied; required approval is valid and subject-bound | Gate-specific approval authority |
| PENDING_APPROVAL | FAIL | Authorized approver rejects passage with rationale | Gate-specific approval authority |
| Any non-terminal active state | BLOCKED | A blocking dependency, security hold, evidence defect, or explicit stop is recorded | Policy engine may enforce a block; authorized authority may impose a hold |
| BLOCKED | `blocked_from_state` (or an explicitly policy-authorized recovery state) | Every blocking condition resolved; resolution evidence verified; the target recovery state is allowed for this gate type | Gate owner plus any authority required by the blocking policy |
| FAIL | IN_PROGRESS | Remediation plan accepted; new attempt/version established | Gate owner; additional approval if policy requires |
| NOT_VERIFIABLE | IN_PROGRESS | Evidence gap has an approved recovery plan and new evidence collection is authorized | Gate owner / designated authority |
| Any eligible state | SUPERSEDED | Replacement gate instance is created and linked; reason and successor recorded | Gate owner and policy-defined authority |

No other transition is permitted unless a later, reviewed policy version explicitly adds it. `PASS` and `SUPERSEDED` are terminal for the specific gate instance. A new review after material change should normally create a new gate attempt or a formally linked successor instance; it must not silently overwrite the earlier PASS.

The matrix requires the following clarifications for implementation:

- `PENDING_REVIEW → PENDING_APPROVAL` is eligible only after an attributable review disposition has been recorded. The reviewer may recommend approval, but this does not replace the gate-specific final approver.
- `BLOCKED` MUST retain `blocked_from_state`, the blocking condition IDs, and the event that imposed the hold. Resumption targets the recorded pre-block state by default; a different recovery state (including `IN_PROGRESS`) is permitted only when the gate-type policy explicitly allow-lists it and the required authority approves it.
- `FAIL → IN_PROGRESS` starts a new `attempt_id` under the same gate definition or a linked successor instance. The failed attempt and its decision remain immutable.
- `SUPERSEDED` creates a successor relationship. A terminal `PASS` is not overwritten or transitioned; its decision validity is handled through the separate validity dimension above.

## 7. Preconditions and dependency evaluation

Preconditions MUST be explicit, typed, and independently evaluable. Examples include:

- Required upstream gate is PASS for the exact applicable policy and subject scope.
- Required CI workflow completed successfully on the exact commit under review.
- Review was submitted by an authorized reviewer who meets independence requirements.
- No unresolved blocking review thread remains where policy requires resolution.
- Evidence is retrievable, attributable, sufficiently fresh, and bound to the target artifact.
- Required approval was issued by the authority assigned to that gate.
- No active hold, revocation, security incident, or policy suspension applies.

Dependencies are non-transitive by default. A dependency graph may determine that gate B requires gate A to pass, but it MUST NOT infer that A's approval also authorizes B's action. Every gate retains its own criteria and authority.

A dependency may be satisfied only by an explicit, current, in-scope decision event. Text labels, PR titles, branch names, elapsed time, CI badges, or an agent's narrative assertion are not sufficient evidence by themselves.

## 8. Authorization and separation of duties

Authorization SHOULD combine role-based permissions with contextual attributes.

### Required authorization attributes

- Principal identity and identity provider.
- Principal type: human, service, or agent.
- Role and granted capability.
- Gate ID, action, and target scope.
- Subject/version binding.
- Grant validity period and revocation status.
- Independence constraints and conflict-of-interest checks.
- Authentication strength appropriate to the action.

### Capability separation

| Capability | Typical holder | Restriction |
|---|---|---|
| Prepare evidence | Developer / agent | Cannot approve own evidence where independence applies |
| Submit transition request | Gate owner / authorized agent | Request is not approval |
| Evaluate technical predicates | Policy engine / verifier | Cannot grant human-only approval |
| Review evidence | Independent reviewer / verifier | Must meet independence requirements |
| Ratify policy | Human Owner | Cannot be inferred from PR review or CI |
| Authorize merge/deployment | Human Owner or explicitly designated authority | Separate, action-specific authorization |
| Execute approved operation | Maintainer / deployment service | Must revalidate authorization immediately before execution |

The policy engine MUST distinguish a technical fact (for example, CI passed) from a governance decision (for example, a reviewer approved the exact commit). An agent identity MUST NOT impersonate a human authority.

## 9. Evidence contract

Each evidence item SHOULD include:

- Evidence ID and type.
- Source system and immutable source locator.
- Artifact identifier and version/commit binding.
- SHA-256 or equivalent digest where applicable.
- Producer identity and collection method.
- Creation and collection timestamps with timezone.
- Verification status and verifier identity.
- Scope, limitations, and expiry/freshness policy.
- Related gate IDs and precondition IDs.

Evidence status should be distinct from gate state. At minimum, evidence records should distinguish `PRESENT`, `VERIFIED`, `STALE`, `REVOKED`, `CONTRADICTORY`, and `UNAVAILABLE`.

A digest establishes content identity relative to the captured bytes; it does not by itself establish authenticity, correctness, independence, or authority. Those properties require separate provenance and authorization checks.

## 10. Decision event and audit trail

Every transition attempt, including denied attempts, MUST produce an auditable event. The event is append-only and SHOULD contain:

| Field | Purpose |
|---|---|
| event_id | Globally unique event identifier |
| gate_id / gate_instance_id | Controlled gate and lifecycle instance |
| prior_state / requested_state | State before request and requested target |
| outcome | ALLOWED, DENIED, or ERROR |
| actor_id / actor_type | Requesting principal |
| approver_id / authority_grant_id | Approver and authorization reference, if applicable |
| subject_binding | Exact artifact/version/commit |
| evidence_refs | Evidence identifiers and digests |
| precondition_results | Each predicate, result, and reason |
| policy_version / engine_version | Reproducibility of evaluation |
| timestamp | Trusted timestamp with timezone |
| reason_code / rationale | Machine-readable reason and human-readable explanation |
| correlation_id / idempotency_key | Traceability and safe retries |
| supersedes_event_id | Link to a corrected or superseding decision |

The event store SHOULD use tamper-evident chaining or an equivalent integrity mechanism, protected backups, access controls, and independent verification. Hash chaining alone MUST NOT be represented as proof against a privileged administrator rewriting the entire store.

### Event durability and external side effects

A state transition and its decision event MUST be committed atomically within the governance data boundary, or the transition MUST be rejected. An external action (such as a GitHub mutation, merge, or deployment) MUST NOT be executed before the authorization decision and its audit event are durably recorded.

Where an approved transition requests an external action, use a durable operation/outbox record containing the action ID, exact target, authorization reference, idempotency key, expiry, and pre-flight requirements. A separate executor consumes that record, revalidates the authorization and target immediately before execution, and records the external result. The executor MUST NOT infer permission from a gate state alone. If the external system times out or returns an ambiguous result, the operation enters reconciliation; it must not be blindly repeated.

## 11. Integration architecture

The future engine SHOULD be decomposed into clear boundaries:

1. **Gate Registry:** gate definitions, instances, owners, dependencies, and current state.
2. **Transition API:** accepts authenticated transition requests and enforces expected-state concurrency.
3. **Policy Evaluator:** evaluates allow-listed transitions and preconditions.
4. **Authorization Service:** validates principal, role, scope, delegation, expiry, revocation, and separation of duties.
5. **Evidence Adapter Layer:** retrieves and normalizes evidence from GitHub, CI, test runners, and approved evidence stores.
6. **Decision Event Store:** append-only decision and denial records.
7. **Human Decision Interface:** presents evidence and obtains explicit human decisions where required.
8. **Agent Permission Gateway:** exposes only scoped capabilities and returns machine-readable denial reasons.
9. **Audit/Reporting Interface:** provides traceable views without granting mutation rights.

External integrations are evidence sources or execution adapters, not independent governance authorities. GitHub PR state, CI status, and deployment status must be reconciled against the engine's policy and authorization record.

## 12. Failure handling and security

The engine MUST deny state-changing operations when:

- Identity cannot be authenticated or authorization cannot be validated.
- The policy version is missing, invalid, or unavailable.
- A required evidence source cannot be retrieved or its digest does not match.
- Evidence is stale, revoked, contradictory, or outside the approved scope.
- The current state changed after the request was prepared.
- An approval is expired, revoked, improperly scoped, or bound to another subject.
- Separation-of-duties rules are violated.
- A required upstream gate is not PASS.
- An audit event cannot be durably recorded.

Retries MUST be idempotent. A repeated request with the same idempotency key must not create duplicate state transitions or duplicate external actions. The system must not execute a merge or deployment merely because a transition request was accepted; execution is a separate capability with its own authorization and immediate pre-flight checks.

The implementation MUST also defend against time-of-check/time-of-use races: immediately before execution, the executor rechecks the exact head/base/target identifiers, current gate decision validity, approval expiry/revocation, applicable upstream gates, active holds, and the operation's idempotency/reconciliation state. Any mismatch denies execution and records a new event.

Emergency override, if ever permitted, must be separately designed, human-authorized, narrowly scoped, time-limited, justified, logged, and independently reviewed. There is no implicit break-glass path in this specification.

## 13. Migration and rollout

### Phase 0 — Human Ledger baseline

- Keep the approved Markdown Gate Ledger as the canonical human-readable record.
- Resolve PR #10's own formal review and merge gates independently.
- Do not change PR #8, PR #9, EPIP, N-01, or DOSA T01–T07 as part of this design.

### Phase 1 — Transition Contract

- Define a machine-readable schema for gate definitions, transition requests, evidence references, authorization grants, and decision events.
- Create positive and negative validation fixtures.
- Establish versioning and compatibility rules.

### Phase 2 — Policy and authorization prototype

- Implement a non-production evaluator with no external write permissions.
- Add explicit role/capability mapping and separation-of-duties checks.
- Verify denial behavior for unknown transitions and missing inputs.

### Phase 3 — Evidence registry and audit prototype

- Normalize evidence references and content digests.
- Implement append-only event recording and integrity verification.
- Test backup, restore, replay, and idempotency.

### Phase 4 — Shadow mode

- Evaluate real proposed transitions without enforcing them.
- Compare engine decisions with authorized human decisions.
- Record false allows, false denials, policy gaps, and evidence retrieval failures.
- Do not connect merge, deployment, or finding-closure write actions.

### Phase 5 — Restricted enforcement pilot

- Only after a separate approval, enforce low-risk, reversible transitions.
- Keep human-only decisions and high-impact operations outside autonomous enforcement.
- Establish rollback, monitoring, incident response, and periodic policy review.

### Phase 6 — DOSA-wide agent governance

- Extend controls to development, evaluator, auditor, and deployment agents.
- Apply least privilege and per-action authorization.
- Require explicit governance approval before enabling each new agent class or operation.

Each phase requires its own entry/exit criteria and approval record. Passing a phase does not automatically authorize the next phase.

## 14. Acceptance criteria for the specification

This specification is ready for implementation planning only when reviewers confirm that:

- State semantics and terminal-state behavior are unambiguous.
- Gate lifecycle state is distinct from decision validity, including suspension, invalidation, expiry, and revocation.
- A blocked gate retains its prior state and can resume only through an explicitly permitted recovery transition.
- A failed attempt can be retried without erasing its previous decision history.
- Every permitted transition has preconditions and an authority assignment.
- Unknown transitions are denied.
- Human-only decisions cannot be performed by agents.
- Evidence and approvals are bound to exact immutable subjects.
- Non-transitive gate dependencies are enforced.
- Denied attempts are auditable.
- Idempotency and stale-state concurrency are addressed.
- State/event durability is guaranteed before external side effects, and ambiguous external outcomes enter reconciliation.
- Execution adapters revalidate authorization and target identity immediately before acting.
- Evidence failure, identity failure, policy failure, and audit-store failure all fail closed.
- The Markdown ledger remains the canonical human-readable record during migration.
- Shadow mode precedes any runtime enforcement.
- Security, operational, and independent governance reviews are completed before implementation approval.

## 15. Open design decisions

The following are intentionally deferred to a reviewed implementation design:

1. JSON Schema dialect and schema repository layout.
2. Authentication provider and service identity model.
3. Policy representation (declarative policy files versus a policy decision service).
4. Event-store technology, retention, backup, and integrity guarantees.
5. Evidence freshness and revocation semantics by evidence type.
6. Human approval UX and step-up authentication requirements.
7. Integration protocol for GitHub and CI adapters.
8. Deployment topology, availability objectives, and disaster recovery.
9. Formal threat model and security test plan.
10. Criteria for migrating the canonical ledger to a machine-readable source of truth.

No technology choice is mandated here unless required by the existing MSEI repository baseline and separately approved.

## 16. Change history

| Date (UTC) | Version | Change | Approval status |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial design-only State Machine architecture specification | Draft; independent review pending |
| 2026-12-02 | 0.1.1 | Clarified decision validity as a separate dimension; defined blocked-state recovery and retry-attempt linkage; added durable event/outbox sequencing, external-action reconciliation, and immediate pre-execution revalidation | Draft; no implementation or enforcement approval |
| 2026-12-02 | 0.1.2 | Aligned the BLOCKED transition target with `blocked_from_state`; alternative recovery states require explicit policy allow-listing and authority | Draft; no implementation or enforcement approval |

## 17. Governance boundary

This document is a draft architecture specification. It does not authorize implementation, activation, enforcement, merge, deployment, test execution, EPIP ratification, N-01 status changes, or any change to PR #8 or PR #9.

**Control statement:** The future Governance State Machine may enforce only the authority it has been explicitly granted. It must never create, infer, expand, or delegate its own authority.
