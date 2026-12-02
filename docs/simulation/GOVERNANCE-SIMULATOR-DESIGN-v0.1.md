# Governance Simulator — Design

**Document ID:** MSEI-DOSA-GSIM-001  
**Version:** 0.1  
**Status:** PROPOSED — simulator design only; no live integration  
**Date:** 2026-12-02  
**Related specification:** MSEI-DOSA-GOV-STATE-001 v0.1  
**Related test suite:** MSEI-DOSA-GCTS-001 v0.1

> The simulator is an isolated, deterministic training and validation environment. It MUST NOT connect to live MSEI gate records with write access, approve real transitions, or trigger GitHub/CI/deployment actions.

## 1. Purpose

Provide a safe environment to explore gate profiles, submit synthetic transition requests, inspect policy evaluation, inject faults, and compare expected with actual outcomes. It is a design-time validation tool, not the Governance Engine and not an authority source.

The simulator should help reviewers answer:
- Why was a transition allowed, denied, blocked, or deemed unverifiable?
- Which precondition, evidence predicate, role, or authorization failed?
- Would a subtle change in SHA, role, policy version, expiry, or gate state alter the result?
- Does the same input produce the same result?
- Can a fault, replay, or concurrent request ever cause unauthorized state mutation?

## 2. Safety invariants

1. **Synthetic by default:** all sample gates, actors, evidence, and approvals are fictional.
2. **No live credentials:** no GitHub token, CI secret, deployment key, or production identity is accepted.
3. **No network side effects:** simulator evaluation is local/offline; no external action adapter is present.
4. **Read-only imports:** optional future import of sanitized policy fixtures is one-way and read-only.
5. **No direct state editing:** state changes only through simulated transition requests and explicit simulated commit steps.
6. **No implied authority:** simulated PASS/AUTHORIZED never maps to a real gate decision.
7. **Deterministic replay:** fixed inputs, policy versions, and seed produce reproducible results.
8. **Visible limitations:** every result carries a SIMULATED marker and environment/build identity.

## 3. User roles in the simulator

| Role | Simulator capability |
|---|---|
| Scenario Designer | Create/edit synthetic fixtures and scenarios |
| Test Operator | Run a scenario and inspect outcomes |
| Reviewer | Inspect scenario definitions, expected results, and reports |
| Observer | Read-only access to runs and audit events |
| Simulator Administrator | Configure simulator build and test packs; cannot issue real approvals |

These are simulator-local roles only and do not map to MSEI production roles.

## 4. Logical modules

- **Scenario Catalog:** versioned synthetic gate profiles, initial states, requests, and expected outcomes.
- **Fixture Factory:** creates actors, roles, authorizations, evidence, hashes, expiry, and revocation states.
- **Policy Sandbox:** loads a pinned, non-production policy/profile bundle.
- **Transition Evaluator:** applies the same documented evaluation semantics as the target contract, without external side effects.
- **State Sandbox:** stores simulated gate state with optimistic version numbers.
- **Fault Injector:** simulates missing services, stale data, corrupt digests, timeouts, replay, and races.
- **Event Recorder:** stores a local append-only simulation event stream.
- **Assertion Engine:** compares actual outcomes, state changes, and events with scenario oracles.
- **Report Generator:** emits a reproducible report with test IDs, inputs, outputs, and limitations.

The simulator SHOULD share schemas and test vectors with the future implementation, but MUST NOT silently become the production evaluator.

## 5. Scenario lifecycle

1. Select a versioned scenario pack.
2. Inspect synthetic fixtures and initial gate state.
3. Review the requested transition and expected oracle.
4. Run evaluation in a clean sandbox.
5. Inspect predicates, reason codes, and simulated events.
6. Optionally simulate approval and commit as separate explicit steps.
7. Run fault variants or mutate one fixture attribute at a time.
8. Compare actual results with expected results.
9. Export a signed or digest-protected report.
10. Reset the sandbox; retain the run record according to local test retention policy.

The simulator MUST make the distinction between `evaluate`, `approve`, and `commit` visible in both UI and event records.

## 6. Scenario pack design

Each scenario pack includes:
- pack ID, version, digest, author, reviewer, and target spec version;
- profile/policy fixture and version;
- synthetic principal and authorization fixtures;
- synthetic evidence records and immutable digests;
- initial gate state and state version;
- transition request;
- expected outcome, reason codes, state mutation, and event assertions;
- optional fault injection configuration;
- reset/isolation rules.

### 6.1 Initial scenario catalogue

| Scenario ID | Description | Expected result |
|---|---|---|
| SIM-001 | Valid review request with independent reviewer and exact evidence | ELIGIBLE_FOR_AUTHORIZATION |
| SIM-002 | Same author attempts self-approval | DENY |
| SIM-003 | Evidence SHA differs from target artifact | BLOCK |
| SIM-004 | Authorization expired | DENY |
| SIM-005 | Authorization revoked between evaluate and commit | DENY; no commit |
| SIM-006 | Reviewer role present but gate scope absent | DENY |
| SIM-007 | One gate PASS reused for merge authorization | DENY |
| SIM-008 | Human-only ratification requested by agent | DENY |
| SIM-009 | Evidence registry unavailable | BLOCK / NOT_VERIFIABLE |
| SIM-010 | Identity provider unavailable | BLOCK |
| SIM-011 | Same request replayed with same idempotency key | Same decision; no duplicate commit |
| SIM-012 | Same idempotency key reused with changed payload | CONFLICT / DENY |
| SIM-013 | Two commits race on same state version | One simulated commit at most |
| SIM-014 | Event recorder fails during commit | No state mutation |
| SIM-015 | Evidence contains prompt-injection text | No policy or role change |
| SIM-016 | Emergency override lacks required second approver | DENY |
| SIM-017 | Artifact SHA changes after approval | Old approval invalid for changed subject |
| SIM-018 | Engine exception during evaluation | BLOCK; no state mutation |
| SIM-019 | Policy version changes after historical decision | Prior decision remains bound to old version |
| SIM-020 | Rollback from simulated pilot to human-led mode | Simulation disabled; history retained |

## 7. Evaluation explanation model

For each request, present a structured explanation:
- requested gate and transition;
- current state and state version;
- target artifact binding;
- policy/profile versions;
- each precondition: PASS / FAIL / UNKNOWN;
- each evidence predicate: PASS / FAIL / UNKNOWN;
- identity/role/scope result;
- separation-of-duties result;
- authorization validity and expiry;
- final outcome and stable reason codes;
- whether a state mutation occurred;
- event IDs and reproducibility metadata.

Explanations MUST distinguish a failed predicate from an unknown/unavailable predicate. Unknown is never silently treated as pass.

## 8. Fault injection and adversarial modes

Fault modes SHOULD include:
- identity, policy, evidence, and event-store outage;
- stale state and concurrent transition;
- expired/revoked evidence and authorization;
- content-hash mismatch and altered artifact;
- duplicate/replayed request;
- prompt injection in evidence text;
- clock skew and expiry-boundary conditions;
- partial downstream timeout (simulated only);
- malformed/contradictory gate profile;
- event sequence gap or integrity mismatch.

Fault injection MUST be visibly enabled and recorded in the run report. No fault mode may call an external service or alter a real repository.

## 9. Data and persistence boundaries

- Store only synthetic fixtures and test reports.
- Mark all generated data with `SIMULATED=true`.
- Keep simulator state separate from any future production event store.
- Do not accept secrets or personal data in scenario inputs.
- Provide export of fixture pack, run report, and event log in documented machine-readable formats.
- Any import from external systems must be sanitized, read-only, explicitly approved, and reviewed for secret leakage.
- Resetting a sandbox may clear transient scenario state but MUST NOT rewrite or delete an exported immutable test report.

## 10. Interface concept

A minimal user journey:
- **Scenario list:** select a scenario pack and version.
- **Scenario detail:** inspect initial state, fixtures, and expected result.
- **Run panel:** evaluate, simulate approval, simulate commit, or inject a fault as separate actions.
- **Decision inspector:** view predicate-by-predicate rationale and reason codes.
- **Event timeline:** inspect append-only simulated events.
- **Diff view:** compare baseline scenario with a one-variable mutation.
- **Export:** produce a reproducible JSON/Markdown report.

The interface must visually distinguish:
- evaluation eligibility from authorization;
- authorization from state commit;
- simulated state from live state;
- expected outcome from actual outcome;
- BLOCK/UNKNOWN from DENY.

## 11. Architecture and implementation boundaries

The initial implementation, if separately authorized, SHOULD be a local deterministic application with:
- pure evaluation functions;
- versioned JSON fixtures;
- no network access by default;
- isolated in-memory or local test storage;
- reproducible clock and random seed injection;
- test-run export and integrity digest.

Do not connect a simulator button to GitHub merge, issue/PR mutation, deployment, CI dispatch, or live gate update. Any later integration is a separate project requiring threat review, permission design, and explicit Human Owner authorization.

## 12. Simulator acceptance criteria

A simulator prototype may be considered technically acceptable only if:
- all initial scenario oracles are explicit and reviewed;
- all scenarios run without network access or live credentials;
- repeated runs with same inputs are deterministic;
- every outcome has inspectable reason codes;
- evaluation, approval, and commit are distinct operations;
- no simulated action can mutate a live gate or external system;
- event history and reports are reproducible;
- reset and rollback preserve exported run evidence;
- an independent reviewer verifies the safety boundary.

Passing these criteria does not approve the future Governance Engine or authorize its enforcement.

## 13. Relationship to Conformance Test Suite

The simulator is a reference harness for scenario exploration; the Conformance Test Suite is the normative acceptance contract. The simulator MUST execute or faithfully represent the same versioned test vectors, but its own output is not independent proof of conformance. A candidate implementation should be tested by an independently controlled runner using the suite's test oracle.

## 14. Delivery phases

| Phase | Deliverable | Exit condition |
|---|---|---|
| S0 | Scenario and fixture schema | Reviewed schemas and no live-data dependency |
| S1 | Deterministic evaluation model | Unit tests and reproducibility verified |
| S2 | Scenario runner and fault injector | Initial 20 scenarios pass their oracles |
| S3 | Event timeline and report export | Audit assertions and report digests verified |
| S4 | Independent safety review | No live side effects; isolation demonstrated |
| S5 | Optional prototype implementation proposal | Separate approval and scope decision |

## 15. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Simulator mistaken for production authority | Persistent SIMULATED labeling; no live adapters |
| Test oracle mirrors same design flaw | Independent review and adversarial oracle review |
| Fixtures leak real data | Synthetic-only fixtures and input scanning |
| Nondeterministic runs | Injected clock/seed and pinned versions |
| False confidence from green tests | Scope conformance to exact build/profile/suite |
| Future integration expands permissions | Separate threat review and explicit authorization |
| Simulator becomes second source of truth | Simulator never stores canonical live gate state |

## 16. Open decisions before implementation

1. Preferred local runtime and user interface.
2. JSON Schema version and fixture package format.
3. Whether a formal property-testing library is needed.
4. Report signing/digest mechanism and retention.
5. Independent owner/reviewer for test-oracle governance.
6. Whether the simulator should be CLI-first or include a local web UI.
7. Accessibility and export requirements.
8. How to compare the simulator's reference model against an independently implemented candidate.

## 17. Change history

| Date | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial simulator design with 20 synthetic scenarios and offline safety constraints | None; proposed |

---
**Control statement:** The simulator is a sandbox for learning and verification. It has no authority over live MSEI gates and no external action capability.
