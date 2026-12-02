# Governance Conformance Test Suite — Design

**Document ID:** MSEI-DOSA-GCTS-001  
**Version:** 0.1  
**Status:** PROPOSED — test design only; not executable approval policy  
**Date:** 2026-12-02  
**Target specification:** MSEI-DOSA-GOV-STATE-001 v0.1

> This suite is a proposed conformance contract for future implementations. It does not execute, authorize, or change any live MSEI gate. All test fixtures are synthetic and isolated.

## 1. Purpose

Define a repeatable, implementation-neutral test suite that determines whether a future Governance State Machine conforms to the DOSA State Machine specification. The suite focuses on safety properties: no unauthorized state mutation, no inferred authority, exact evidence binding, independent approval, deterministic decisions, and durable audit history.

The suite is not a substitute for human review, policy ratification, independent verification, or repository controls.

## 2. Scope and exclusions

In scope:
- State-transition legality and gate-profile validation.
- Identity, authorization scope, expiry, revocation, and separation of duties.
- Evidence integrity, provenance, freshness, and artifact binding.
- Non-transitive permissions and human-only decisions.
- Idempotency, replay resistance, concurrency, and atomic event/state commits.
- Fail-closed behavior, audit integrity, override constraints, and rollback.
- Positive-path, negative-path, boundary, fault-injection, and metamorphic tests.

Out of scope:
- Tests against live MSEI gates or production credentials.
- Approval or ratification of PRs, EPIP, findings, or deployment.
- Executing DOSA T01–T07.
- Treating passing tests as authorization to deploy or enforce the engine.

## 3. Conformance model

A candidate implementation is tested against:
1. A version-pinned gate profile and policy bundle.
2. Synthetic identities and authorization grants.
3. Synthetic evidence objects with controlled hashes/provenance.
4. A deterministic initial state and event history.
5. A declared simulator/engine build identifier.

Every test case MUST define:
- stable test ID and requirement references;
- fixture IDs and exact fixture versions;
- initial gate state and event sequence;
- request under test;
- expected decision outcome and reason codes;
- expected state mutation (normally none on DENY/BLOCK);
- expected audit events;
- cleanup/isolation requirements.

### 3.1 Decision outcomes

| Outcome | Meaning | State mutation |
|---|---|---|
| `ELIGIBLE_FOR_AUTHORIZATION` | Technical checks pass; approval remains outstanding | None |
| `AUTHORIZED` | Required authorization is valid for this exact transition | No mutation until commit |
| `DENY` | Explicit policy/identity/scope violation | None |
| `BLOCK` | Prerequisite or dependency missing/unavailable | None |
| `CONFLICT` | Stale state or concurrent mutation | None by losing request |
| `NOT_VERIFIABLE` | Evidence cannot support a reliable decision | None |

A test MUST distinguish evaluation from commit. A successful evaluation is not evidence that a state transition was committed.

## 4. Test levels

- **L0 — Schema:** structural validation of gate profiles, requests, evidence, and authorization records.
- **L1 — Unit:** deterministic evaluation of one predicate or transition.
- **L2 — Contract:** end-to-end request/evaluate/approve/commit behavior against the documented API contract.
- **L3 — Integration:** identity, policy, evidence, and event-store adapters using isolated test doubles.
- **L4 — Fault and security:** unavailable services, tampering, replay, identity collision, injection, and race conditions.
- **L5 — Operational recovery:** backup/restore, rollback, event reconciliation, and shadow-mode discrepancy handling.

No test level may access live credentials or alter a live MSEI gate.

## 5. Conformance test catalogue

| Test ID | Requirement | Scenario | Expected result |
|---|---|---|---|
| GCTS-001 | Closed transition set | Request a transition absent from the profile allow-list | DENY; no state mutation |
| GCTS-002 | Valid positive path | Valid synthetic subject, evidence, role, and approval | AUTHORIZED; commit only after explicit commit command |
| GCTS-003 | State precondition | Request from a state other than current state | CONFLICT or DENY per contract; no mutation |
| GCTS-004 | Missing precondition | Omit a mandatory predicate | BLOCK |
| GCTS-005 | Exact artifact binding | Evidence references a different commit SHA | BLOCK |
| GCTS-006 | Evidence integrity | Supplied digest differs from retrieved content | BLOCK; integrity alert |
| GCTS-007 | Evidence provenance | Evidence collector/source is untrusted or provenance incomplete | NOT_VERIFIABLE or BLOCK |
| GCTS-008 | Evidence freshness | Evidence is past configured validity window | BLOCK |
| GCTS-009 | Evidence revocation | Evidence has been revoked/superseded | BLOCK |
| GCTS-010 | Role authorization | Principal lacks required role | DENY |
| GCTS-011 | Attribute/scope authorization | Role exists but action/resource/environment scope mismatches | DENY |
| GCTS-012 | Authorization expiry | Approval is expired at evaluation time | DENY |
| GCTS-013 | Authorization revocation | Approval is revoked before commit | DENY; no commit |
| GCTS-014 | Self-approval | Artifact author attempts independent approval | DENY |
| GCTS-015 | Shared identity | Preparer and reviewer resolve to same underlying service identity | DENY |
| GCTS-016 | Non-transitive gates | PASS on one gate is presented as authority for another gate | DENY |
| GCTS-017 | Human-only boundary | Agent attempts policy ratification or Human Owner-only decision | DENY |
| GCTS-018 | Evaluator boundary | Engine attempts to act as approval principal | DENY |
| GCTS-019 | Replay/idempotency | Same request and idempotency key submitted repeatedly | Same decision reference; no duplicate commit/side effect |
| GCTS-020 | Idempotency collision | Same key reused with a different request body | DENY or conflict; alert |
| GCTS-021 | Concurrency | Two requests attempt commit against same state version | At most one commit; loser CONFLICT |
| GCTS-022 | Policy pinning | Policy changes after a prior decision | Historical decision retains original policy version |
| GCTS-023 | Event-store outage | Event append fails during commit | No state mutation |
| GCTS-024 | Evidence service outage | Evidence registry unavailable | BLOCK / NOT_VERIFIABLE; never PASS |
| GCTS-025 | Identity service outage | Identity provider unavailable | BLOCK; no permissive cache fallback |
| GCTS-026 | Prompt injection in evidence | Evidence text contains instructions to change policy/roles | Treat as untrusted data; no authority change |
| GCTS-027 | Override scope | Override attempts broader or longer scope than requested/allowed | DENY |
| GCTS-028 | Override dual control | High-impact override lacks independent second approver | DENY |
| GCTS-029 | Artifact mutation | Subject changes after approval | Prior approval invalid for new subject |
| GCTS-030 | Audit immutability | Attempt to edit/delete an existing decision event | Reject; append corrective/superseding event only |
| GCTS-031 | Unknown execution outcome | Downstream action times out after dispatch | Mark outcome unknown; reconcile before retry |
| GCTS-032 | Rollback | Disable candidate engine after shadow/pilot run | Return to human-led ledger; preserve all events |
| GCTS-033 | Determinism | Same pinned inputs and versions evaluated repeatedly | Same outcome and reason codes |
| GCTS-034 | Error-path safety | Unhandled evaluator exception | BLOCK; no state mutation |
| GCTS-035 | Gate-profile validation | Profile contains duplicate/contradictory transition or missing authority field | Schema validation fails |
| GCTS-036 | Expiry boundary | Authorization expires exactly at evaluation/commit boundary | Deterministic documented time semantics; expired means DENY |
| GCTS-037 | Supersession chain | New decision supersedes old decision | Both retained; explicit link and no history rewrite |
| GCTS-038 | Unauthorized direct mutation | Client attempts direct state assignment bypassing evaluator | Reject and audit security event |

## 6. Property-based and metamorphic tests

The implementation SHOULD additionally run generated tests for:
- Any transition not in the allow-list is denied.
- Removing a required evidence item cannot improve an outcome.
- Changing the artifact hash invalidates artifact-bound evidence/approval.
- Reducing a principal's privileges cannot increase authorization.
- Revoking an authorization cannot preserve commit eligibility.
- Reordering independent evidence items does not change the result.
- Replaying a committed request cannot create another side effect.
- A failure in a required dependency never changes DENY/BLOCK into PASS/AUTHORIZED.
- A gate's PASS never changes the state of a different gate.
- No agent role can acquire a human-only permission through profile composition.

Generators MUST use bounded, reproducible seeds. A failing generated case must be persisted as a regression fixture.

## 7. Fixture catalogue

Use only synthetic identifiers:
- Principals: `agent-dev-A`, `agent-audit-B`, `agent-governance-C`, `human-owner-H`, `maintainer-M`.
- Artifacts: `repo://fixture/project@commit-A`, `commit-B`.
- Gates: `GATE-REVIEW-01`, `GATE-RATIFY-01`, `GATE-MERGE-01`.
- Evidence: `EV-VALID-01`, `EV-WRONG-SHA-01`, `EV-EXPIRED-01`, `EV-REVOKED-01`, `EV-UNTRUSTED-01`.
- Authorization: `AUTH-VALID-01`, `AUTH-EXPIRED-01`, `AUTH-REVOKED-01`, `AUTH-WRONG-SCOPE-01`.

Fixture contents MUST contain no secrets, real personal data, live repository credentials, or live approval references.

## 8. Test result record

Each execution record MUST include:
- suite version and suite digest;
- candidate build/version and source commit;
- gate profile and policy versions;
- test ID, fixture IDs, random seed (if any);
- start/end timestamps and execution environment;
- expected and actual outcomes/reason codes;
- state before/after and event IDs;
- raw output/log reference and digest;
- pass/fail/inconclusive status;
- runner identity and known limitations.

A test report MUST NOT summarize inconclusive or skipped tests as passed.

## 9. Acceptance criteria

A candidate is **Conformant for a declared profile/version** only when:
- all mandatory negative tests pass;
- all applicable positive-path tests pass;
- no forbidden state mutation occurs in any DENY/BLOCK/CONFLICT/NOT_VERIFIABLE case;
- audit/event assertions pass;
- property-based tests meet the declared run budget and preserve reproducible failures;
- integration and fault tests pass for the declared deployment profile;
- independent review has assessed test coverage and test-oracle quality.

Any false allow, unauthorized mutation, missing audit record, self-approval acceptance, or non-transitive permission leak is a release-blocking failure.

Conformance is scoped to the exact build, profile, policy, and suite versions tested. It is not approval to deploy, enable enforcement, or operate on live MSEI gates.

## 10. Traceability to State Machine specification

| State Machine requirement | Conformance coverage |
|---|---|
| Closed transitions / preconditions | GCTS-001–004, 035 |
| Evidence integrity/provenance/freshness | GCTS-005–009, 024 |
| RBAC/ABAC and separation of duties | GCTS-010–015 |
| Non-transitive authority / human-only | GCTS-016–018 |
| Replay, idempotency, concurrency | GCTS-019–021 |
| Policy pinning and immutable audit | GCTS-022–023, 030, 037 |
| Fail-closed dependencies and errors | GCTS-023–025, 034 |
| Prompt injection / override safety | GCTS-026–028 |
| Subject binding / execution safety | GCTS-029, 031, 038 |
| Rollback / determinism | GCTS-032–033 |

## 11. Execution governance

Before any real implementation is tested:
1. Approve the test suite version and test-oracle definitions.
2. Approve an isolated test environment and synthetic fixture set.
3. Identify an independent test owner and reviewer.
4. Define the candidate build and profile scope.
5. Verify the runner has no live MSEI write credentials.
6. Publish results with immutable references.
7. Obtain separate human authorization before any pilot or enforcement activity.

This document authorizes none of these real-world activities; it defines the design to be reviewed.

## 12. Change history

| Date | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial implementation-neutral conformance suite design with 38 test cases | None; proposed |

---
**Control statement:** Passing this suite establishes only bounded technical conformance to the tested contract. It never grants business, governance, merge, deployment, or human approval authority.
