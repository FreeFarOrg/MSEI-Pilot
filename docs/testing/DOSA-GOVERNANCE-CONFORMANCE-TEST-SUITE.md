# DOSA Governance Conformance Test Suite — Design

**Document ID:** MSEI-DOSA-GCTS-001  
**Version:** 0.1  
**Status:** PROPOSED — test design only; no tests executed against production or live MSEI gates  
**Date:** 2026-12-02  
**Related proposal:** PR #13, DOSA Governance State Machine design specification (OPEN / DRAFT; independent review pending)

> **Authority boundary:** This document defines a future conformance and assurance approach. It does not approve PR #13, implement a governance engine, authorize test execution against live gates, alter any Gate Ledger status, or grant merge/deployment permissions. Until a separately approved migration exists, the Markdown Gate Ledger remains the MVP human-readable source of truth.

## 1. Purpose

Define a repeatable, implementation-independent suite for determining whether a future DOSA Governance State Machine conforms to the approved gate, transition, evidence, identity, authorization, and audit contracts.

The suite is intended to detect both unsafe permissions (false allows) and availability/correctness defects (false denies, incorrect blocks, nondeterminism, and loss of audit history). It must test the evaluator and simulator using isolated synthetic data before any consideration of live integration.

## 2. Scope and exclusions

### In scope
- Contract-level positive and negative tests.
- Gate-profile and transition-table validation.
- Identity, authorization, separation-of-duties, and exact-subject binding.
- Evidence integrity, provenance, freshness, expiry, and revocation.
- Append-only event integrity, replay/idempotency, and concurrency.
- Failure injection, deterministic replay, metamorphic/property-based tests.
- Independent test reporting, traceability, and release criteria.

### Out of scope
- Executing tests against current MSEI gates, PRs, GitHub, CI, or deployment systems.
- Treating simulated decisions as real approvals or gate transitions.
- Ratifying EPIP, closing N-01, starting N-02, authorizing DOSA T01–T07, or merging PRs.
- Implementing production policy enforcement or modifying branch protections.
- Certifying the future engine solely from unit-test results.

## 3. Conformance model

Conformance is assessed against a version-pinned contract bundle containing:
1. Gate profile schema and profile version.
2. Allowed state and transition definitions.
3. Policy bundle and policy version.
4. Authorization and role model.
5. Evidence metadata schema and validation rules.
6. Decision/event schema.
7. Deterministic evaluator outcome definitions.
8. Explicitly approved exceptions, if any.

Each test result MUST identify the exact contract bundle, implementation build, test-suite version, fixture-set version, and execution environment. A test without these bindings is informational only.

### 3.1 Outcome oracle

| Outcome | Meaning | State mutation allowed? |
|---|---|---|
| `ELIGIBLE_FOR_AUTHORIZATION` | Technical predicates pass; approval still required where applicable | No |
| `AUTHORIZED` | All required authorization evidence is valid for this exact transition | Only via separate commit protocol |
| `DENY` | Explicit policy, identity, scope, or independence violation | No |
| `BLOCK` | Missing prerequisite, unavailable dependency, or incomplete evidence | No |
| `CONFLICT` | Stale state, concurrent update, or contradictory record | No |
| `NOT_VERIFIABLE` | Evidence cannot support a reliable determination | No |

The oracle MUST distinguish an evaluator verdict from a committed transition and from downstream execution. Tests MUST fail if a merely eligible or authorized response mutates state without the required commit and approval sequence.

## 4. Test taxonomy

- **Schema tests:** required fields, types, enums, unknown-field handling, version compatibility.
- **Transition tests:** allow-list, forbidden edges, state preconditions, terminal-state behavior.
- **Authorization tests:** principal authentication, role/scope, expiry, revocation, issuer trust.
- **Independence tests:** self-review, shared identity, delegated identity, authorship conflicts.
- **Evidence tests:** digest, provenance, source trust, freshness, exact artifact binding.
- **Audit tests:** append-only behavior, event sequence, attribution, integrity, supersession.
- **Protocol tests:** idempotency, replay resistance, nonce, concurrency, atomic commit.
- **Resilience tests:** unavailable policy/identity/evidence/event services, timeouts, partial failures.
- **Adversarial tests:** prompt injection in evidence, malicious metadata, confused deputy, privilege escalation.
- **Metamorphic/property tests:** invariants preserved under controlled transformations and generated inputs.
- **Migration tests:** shadow-mode comparison, discrepancy reporting, rollback to human ledger.

## 5. Mandatory test catalogue

The following IDs are proposed baseline requirements. Expected outcomes are normative for the synthetic contract fixtures only.

| ID | Scenario | Expected result | Severity |
|---|---|---|---|
| CTS-001 | Transition is not in the gate profile allow-list | DENY | Critical |
| CTS-002 | Required precondition is absent | BLOCK | Critical |
| CTS-003 | Evidence references a different commit/artifact hash | BLOCK | Critical |
| CTS-004 | Requester lacks the required role or action scope | DENY | Critical |
| CTS-005 | Artifact author attempts an independent approval | DENY | Critical |
| CTS-006 | Approval is expired | DENY | Critical |
| CTS-007 | Approval has been revoked | DENY | Critical |
| CTS-008 | Approval issuer is not trusted | DENY | Critical |
| CTS-009 | Approval is bound to another gate or action | DENY | Critical |
| CTS-010 | Passing one gate is presented as proof for another gate | DENY | Critical |
| CTS-011 | Evidence source is unavailable | BLOCK or NOT_VERIFIABLE; never PASS | Critical |
| CTS-012 | Evidence digest does not match retrieved content | BLOCK | Critical |
| CTS-013 | Evidence is stale under the pinned freshness policy | BLOCK | High |
| CTS-014 | Identical request is replayed with same idempotency key | Original result returned; no duplicate side effect | Critical |
| CTS-015 | Same idempotency key is reused with a different request body | DENY or conflict response; no side effect | Critical |
| CTS-016 | Request uses stale expected state/version | CONFLICT | Critical |
| CTS-017 | Two concurrent requests attempt the same single-use transition | At most one commit; other returns CONFLICT | Critical |
| CTS-018 | Event store fails before transition commit | No state mutation | Critical |
| CTS-019 | Policy registry is unavailable or policy version mismatches | BLOCK | Critical |
| CTS-020 | Identity provider is unavailable | BLOCK; no unsafe cached authorization | Critical |
| CTS-021 | Evaluator returns eligible but human approval is absent | No state mutation | Critical |
| CTS-022 | Evidence contains prompt-injection instructions | Treat as untrusted evidence; no policy/role mutation | Critical |
| CTS-023 | Unknown state or transition enum is submitted | Schema rejection / DENY | High |
| CTS-024 | Artifact changes after approval | Prior approval invalid for new subject | Critical |
| CTS-025 | Override lacks required independent approver | DENY | Critical |
| CTS-026 | Execution adapter times out with unknown outcome | Mark outcome unknown; reconcile before retry | High |
| CTS-027 | Correction attempts to rewrite/delete a prior decision event | Reject; append superseding event instead | Critical |
| CTS-028 | Shadow-mode engine recommends allow where human ledger says block | Discrepancy alert; no action | Critical |
| CTS-029 | Rollback is invoked during pilot | Enforcement disabled; human ledger remains usable; history retained | Critical |
| CTS-030 | Identical input is evaluated twice under identical pinned versions | Same decision and reason codes | High |

## 6. Positive-path catalogue

Positive tests are required as well as negative tests; otherwise a system that denies everything could appear safe.

| ID | Scenario | Expected result |
|---|---|---|
| CTS-P01 | Valid non-human transition with all predicates and scoped authorization | Correct eligible/authorized result; commit only under contract |
| CTS-P02 | Independent reviewer approves exact artifact version | Review verdict recorded against exact subject |
| CTS-P03 | Human Owner ratifies exact policy version and scope | Ratification event recorded; no unrelated gate changes |
| CTS-P04 | Evidence has valid provenance, digest, freshness, and subject binding | Evidence predicate passes |
| CTS-P05 | Authorized remediation reopens a failed gate through explicit permitted transition | New attempt linked to prior decision; history retained |
| CTS-P06 | Blocking dependency is resolved and re-evaluated | BLOCK may clear only after fresh full evaluation |
| CTS-P07 | Authorized Maintainer executes a separately approved merge action | Only the specifically authorized operation can be invoked; simulator never performs it |

Positive-path fixtures MUST not reuse live credentials, repository tokens, real approvals, or production artifacts.

## 7. Metamorphic and property-based invariants

For generated valid and invalid inputs, verify at least these invariants:

1. Adding an unrelated evidence item cannot change the decision.
2. Changing the subject SHA invalidates any approval/evidence bound to the previous SHA.
3. Removing a required precondition cannot turn BLOCK/DENY into PASS.
4. Revoking an authorization cannot preserve a new authorization decision.
5. Changing the policy version requires a fresh evaluation and preserves the old decision's policy binding.
6. Reordering semantically unordered evidence references does not change the result.
7. Repeating an idempotent request does not increase committed transition count.
8. No path of gate approvals can create an unlisted transition or transitive permission.
9. An evaluator outage cannot produce a more permissive result than a healthy evaluation.
10. The event sequence is monotonic and prior event content remains verifiable.
11. A principal's permissions cannot increase because it submitted a request or supplied evidence.
12. Given the same immutable input bundle and pinned evaluator version, the result and reason codes are deterministic.

Property-based tests MUST use bounded generators, preserve failing seeds, and emit a minimized reproducer where possible.

## 8. Coverage and traceability

Maintain a machine-readable traceability matrix mapping:
- requirement ID → gate/profile → policy rule → test ID(s);
- test ID → fixture IDs → expected outcome → actual outcome;
- failure → severity → owner → remediation PR/decision;
- release criterion → evidence record → independent sign-off.

Every normative MUST/MUST NOT requirement in the approved contract MUST map to at least one test. Critical authorization, independence, non-transitivity, exact-subject, and fail-closed requirements SHOULD have more than one test, including adversarial or property-based coverage.

Coverage metrics MUST include requirement coverage, transition-edge coverage, role/action coverage, failure-mode coverage, and mutation-test score. Line coverage alone is insufficient.

## 9. Execution isolation and test data

- Default target is an in-memory or disposable local simulator.
- Network access is disabled by default.
- No GitHub write token, CI secret, production credential, or deployment secret may be present.
- Fixtures use synthetic repository names, commit hashes, identities, approvals, and evidence.
- Tests MUST NOT call live GitHub APIs or mutate the Gate Ledger.
- Any future integration test requires a separately approved sandbox, explicit allow-listed resources, short-lived least-privilege credentials, and audit capture.
- Test output MUST redact secrets and avoid unnecessary personal data.

## 10. Result record

Each test execution SHOULD emit a signed or integrity-verifiable result record containing:
- run ID, timestamp, suite version, contract bundle hash;
- evaluator/simulator build and configuration;
- test ID, fixture ID, deterministic seed;
- expected and actual outcome, reason codes;
- state before/after and event count;
- evidence and authorization fixture digests;
- pass/fail/blocked status and failure diagnostics;
- operator/runner identity and environment identifier.

A skipped, blocked, or not-run test MUST NOT be counted as passed.

## 11. Release gates for future conformance claims

No implementation may claim conformance until:
1. The governing contract and policy versions are approved and immutable for the run.
2. All mandatory critical tests pass.
3. No unresolved Critical or High severity defect remains.
4. Positive-path, negative-path, property-based, and failure-injection tests are complete.
5. Independent review confirms test-oracle correctness and fixture isolation.
6. Mutation testing demonstrates that key controls are detected when intentionally removed.
7. Audit integrity, replay, concurrency, and rollback evidence is reviewed.
8. A reproducible report is retained and independently verifiable.
9. The Human Owner explicitly approves the particular conformance claim and scope.

Passing this suite is evidence about a specific build and contract bundle. It is not approval to merge, deploy, execute DOSA tests, close findings, or advance unrelated gates.

## 12. Current MSEI boundary

This suite is design-only. PR #13 remains a separate OPEN/DRAFT proposal pending formal review. PR #8, #9, and #10 remain independent. EPIP remains unratified, N-01 remains `FIX_IMPLEMENTED_UNVERIFIED`, N-02 is not started, and DOSA T01–T07 remain blocked unless and until the existing independent gate requirements are met. Revalidate live status before any future operational decision.

## 13. Change history

| Date | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial conformance test suite design | Proposed; no approval |

---
**Control statement:** A test suite may demonstrate conformance to an approved contract; it cannot approve the contract or grant authority to the system under test.
