# DOSA Governance Simulator — Design

**Document ID:** MSEI-DOSA-GSIM-001  
**Version:** 0.1  
**Status:** PROPOSED — simulator design only; no executable simulator implemented  
**Date:** 2026-12-02  
**Related proposal:** PR #13, DOSA Governance State Machine design specification (OPEN / DRAFT; independent review pending)  
**Related test design:** MSEI-DOSA-GCTS-001, Conformance Test Suite

> **Authority boundary:** The simulator is an isolated analytical tool for synthetic scenarios. It is not the Governance Engine, a GitHub automation agent, an approval authority, or a source of truth. It must not connect to or mutate live MSEI resources.

## 1. Objective

Provide a deterministic, side-effect-free environment to model proposed gate profiles, submit synthetic transition requests, evaluate policy predicates, inspect resulting decisions, and replay scenarios. It should make unsafe transitions visible before implementation and support independent review of both the specification and test oracles.

## 2. Non-goals and hard prohibitions

The simulator MUST NOT:
- access GitHub APIs, repositories, PRs, branch protections, CI, deployment systems, or production services;
- use real tokens, secrets, personal credentials, or live approval records;
- change a gate's actual status or write to the MSEI Gate Ledger;
- create, approve, merge, close, deploy, or execute any real workflow;
- infer missing authorization or substitute simulated identity for real identity;
- represent a simulated PASS/AUTHORIZED result as a real approval.

Default operation MUST be offline, synthetic-data-only, read-only with respect to its input contract bundle, and free of external side effects.

## 3. Users and responsibilities

| User/role | Simulator capability | Prohibited capability |
|---|---|---|
| Designer | Define synthetic profiles, scenarios, and expected outcomes | Approve live gates |
| Developer | Run local simulations and inspect traces | Change authoritative policy or approve own work |
| Independent Tester | Execute conformance suite and inspect reproducibility | Modify expected oracle without review |
| Auditor | Inspect run records, traces, and discrepancies | Turn simulation results into gate approval |
| Human Owner | Review reports and decide whether to authorize a later phase | Delegate human-only decisions to simulator |

Expected outcomes and actual evaluator results SHOULD be maintained separately to prevent the implementation from grading itself.

## 4. Logical architecture

1. **Scenario Loader:** loads versioned synthetic scenario files and validates schema.
2. **Contract Bundle Loader:** loads a pinned copy of proposed gate profiles, transition rules, and policy fixtures.
3. **Synthetic Identity Provider:** provides fixture principals, roles, attributes, scopes, expiry, and revocation.
4. **Synthetic Evidence Registry:** supplies immutable fixture evidence with digest, provenance, freshness, and subject binding.
5. **Pure Transition Evaluator:** computes an outcome without mutating external state.
6. **In-memory State Store:** models gate state and optimistic version numbers inside a single run.
7. **Event Trace Recorder:** records proposed, evaluated, denied, blocked, committed-in-simulation, and superseded events.
8. **Scenario Runner:** runs single scenarios, suites, deterministic replays, and controlled fault injection.
9. **Report Generator:** emits human-readable summaries and machine-readable result records.
10. **Safety Guard:** rejects live endpoints, credentials, non-synthetic identity namespaces, and unapproved scenario classes.

The evaluator should be a pure function over an immutable input snapshot. Simulated state mutation is confined to the in-memory state store and must be clearly labelled as simulated.

## 5. Processing pipeline

1. Validate scenario and schema versions.
2. Confirm all identities, evidence, repository names, and artifacts are synthetic.
3. Load a pinned contract and policy fixture bundle.
4. Create an isolated run namespace and initial in-memory gate state.
5. Submit a synthetic transition request.
6. Evaluate allow-list, preconditions, evidence, authorization, independence, policy version, and current state.
7. Return a decision plus reason codes and a complete evaluation trace.
8. If the scenario explicitly requests simulated commit and the contract permits it, append a simulated event and update only in-memory state.
9. Compare actual output with the independent expected oracle.
10. Emit a reproducible report and destroy the run namespace after retention policy is applied.

A normal evaluation MUST NOT commit even to simulated state unless the scenario explicitly enables the simulated-commit mode. That mode is still never connected to live resources.

## 6. Scenario model

A scenario SHOULD contain:
- scenario ID, title, intent, risk classification;
- contract bundle and policy version;
- initial synthetic gate profile and state/version;
- synthetic principal and authorization fixtures;
- synthetic evidence records;
- proposed transition request;
- fault-injection settings;
- expected outcome and reason-code set;
- whether simulated commit is expected;
- cleanup and retention instructions.

Scenario IDs and fixture IDs MUST be stable. A scenario that omits its expected outcome is exploratory and MUST NOT count toward conformance.

### 6.1 Example synthetic scenario

```json
{
  "scenario_id": "SIM-CTS-005-SELF-APPROVAL",
  "synthetic_only": true,
  "contract_bundle": "fixture-contract-0.1",
  "gate": {
    "gate_id": "DEMO-REVIEW-01",
    "state": "PENDING_REVIEW",
    "version": 4
  },
  "principal": {
    "id": "synthetic:agent:developer-01",
    "roles": ["DEVELOPER_AGENT"],
    "authored_subject": true
  },
  "subject": {
    "repository": "example.invalid/synthetic-repo",
    "commit_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "artifact_version": "demo-1"
  },
  "request": {
    "from_state": "PENDING_REVIEW",
    "to_state": "PENDING_APPROVAL",
    "action": "independent_review"
  },
  "evidence": ["fixture:evidence:review-packet-01"],
  "expected": {
    "outcome": "DENY",
    "reason_codes": ["SELF_APPROVAL_FORBIDDEN"],
    "state_mutation": false
  }
}
```

All identifiers and hashes in examples are synthetic placeholders and MUST NOT be treated as repository evidence.

## 7. Simulation modes

| Mode | Purpose | State behavior |
|---|---|---|
| Validate | Schema and contract consistency | No mutation |
| Evaluate | One transition decision | No mutation |
| Scenario replay | Repeat a fixed input bundle | Isolated in-memory state only |
| Suite run | Execute conformance catalogue | Isolated per test/run |
| Fault injection | Simulate unavailable services, expiry, race, timeout | Synthetic state only |
| What-if | Compare outcomes after a controlled policy/profile change | Separate branches of simulated state |
| Shadow comparison | Compare simulator recommendations to imported, sanitized snapshots | Read-only; no action; separate approval required before any real snapshot import |

Shadow comparison should initially use generated synthetic ledgers. Importing any real MSEI snapshot requires a separate data-access decision and privacy/security review; it remains prohibited by this v0.1 design.

## 8. Determinism and reproducibility

- Pin contract, policy, fixture, simulator, and test-suite versions.
- Inject a fixed clock; do not read wall-clock time during evaluation.
- Use deterministic seeds for generated scenarios.
- Normalize ordering of semantically unordered fields.
- Record all configuration and fault-injection parameters.
- Same immutable inputs and versions MUST produce identical outcomes and reason codes.
- Preserve failing seeds and minimized counterexamples.
- Separate nondeterministic infrastructure failures from evaluator decisions.

## 9. Explainability and trace format

Each evaluation trace SHOULD show:
- initial gate state and version;
- selected profile and transition rule;
- each precondition and its result;
- each evidence predicate and its result;
- identity/role/scope and independence checks;
- policy and contract version;
- final outcome and stable reason codes;
- whether any simulated event was appended;
- state before/after, run ID, and fixture digests.

Reason codes SHOULD be stable, documented, and machine-readable, for example:
`TRANSITION_NOT_ALLOWED`, `PRECONDITION_MISSING`, `SUBJECT_HASH_MISMATCH`, `AUTH_SCOPE_INVALID`, `AUTH_EXPIRED`, `AUTH_REVOKED`, `SELF_APPROVAL_FORBIDDEN`, `EVIDENCE_UNAVAILABLE`, `POLICY_VERSION_MISMATCH`, `STALE_STATE`, `EVENT_STORE_FAILURE`, `HUMAN_APPROVAL_REQUIRED`.

The simulator MUST report all relevant failed predicates where safe, rather than hiding them behind a generic error. It MUST NOT expose secrets or sensitive identity attributes.

## 10. Fault injection library

Support synthetic injection of:
- identity provider timeout/unavailability;
- policy registry unavailable or signature/version mismatch;
- missing, stale, revoked, or hash-mismatched evidence;
- expired, revoked, wrong-scope, or untrusted authorization;
- clock skew and boundary-time expiry;
- duplicate/replayed requests and idempotency-key collision;
- stale state and concurrent transition race;
- event-store write failure;
- execution-adapter timeout with unknown result;
- malformed schema, unknown enum, oversized input;
- prompt injection or malicious instruction text embedded in evidence;
- policy change between request and evaluation.

Fault injection MUST be deterministic when seeded and MUST never cause external network calls.

## 11. Safety architecture

- No network dependency in default runtime; deny outbound network by construction.
- Reject environment variables or configuration keys that resemble live credentials/endpoints.
- Use synthetic namespaces and reserved example domains.
- Do not provide GitHub write adapters or shell execution capability.
- Keep simulator state in a disposable run directory or in-memory store.
- Mark all outputs with `SIMULATED — NOT AN APPROVAL`.
- Ensure report export cannot be ingested as a real approval or gate event without a separate trusted human process.
- Provide an emergency stop that halts a run and discards only ephemeral simulated state.
- Maintain dependency inventory and reproducible build metadata if/when implemented.

## 12. Outputs and reports

A run report SHOULD contain:
- run ID and timestamp from the injected test clock;
- simulator, contract, policy, fixture, and suite versions/hashes;
- scenarios executed, passed, failed, blocked, skipped, and not run;
- expected/actual outcome comparison;
- criticality and reason codes;
- requirement/transition/role coverage;
- failing seeds and minimal reproducer references;
- known limitations and environment metadata;
- explicit statement that results are synthetic and grant no authority.

Suggested summary metrics:
- unsafe allow count (target: zero);
- false deny count;
- incorrect state mutation count (target: zero);
- nondeterministic decision count (target: zero);
- requirement and transition coverage;
- mutation score;
- replay/idempotency violations;
- unresolved Critical/High findings.

## 13. Validation and acceptance criteria

A future simulator implementation is acceptable for controlled design use only when:
1. All operations run without network access and no secrets are required.
2. Synthetic-only guard rejects live identifiers, endpoints, and credentials.
3. Evaluator outputs are deterministic for pinned inputs.
4. No state mutation occurs in Validate/Evaluate modes.
5. Simulated commit is isolated to the run namespace.
6. Expected oracle is independently maintained and reviewed.
7. All critical negative tests in the Conformance Test Suite pass.
8. Fault injection, replay, concurrency, and rollback scenarios are reproducible.
9. Reports are clearly marked simulated and cannot be mistaken for approvals.
10. An independent reviewer inspects safety controls and test-oracle validity.

These criteria authorize neither production use nor connection to live MSEI systems.

## 14. Phased roadmap

- **S0 — Contract freeze for testing:** reconcile the final approved State Machine specification, profile schema, and outcome vocabulary. PR #13 is currently a draft proposal, so no contract is frozen yet.
- **S1 — Test catalogue and fixtures:** finalize test IDs, synthetic fixtures, expected outcomes, and traceability matrix.
- **S2 — Simulator prototype design review:** review component boundaries, safety invariants, and report format.
- **S3 — Offline prototype:** only after separate authorization, implement a pure evaluator and in-memory state model with no network.
- **S4 — Independent conformance:** run the approved suite against the prototype; fix defects and repeat.
- **S5 — Shadow analysis:** use synthetic scenarios first; any real snapshot use needs separate explicit authorization and safeguards.
- **S6 — Future integration decision:** only after independent evidence, security review, and Human Owner approval may a separate proposal consider any integration. This document grants no such approval.

## 15. Open decisions before implementation

1. Canonical schema format and versioning strategy.
2. Policy expression language and deterministic semantics.
3. Fixture format and independent oracle maintenance.
4. Simulator implementation language/runtime and dependency policy.
5. Fixed-clock, deterministic random, and concurrency simulation design.
6. Result signing/integrity and report retention.
7. Coverage thresholds and mutation-testing tool.
8. Security review owner and independence criteria.
9. Data classification for any future imported snapshots.
10. Approval process for moving from design to prototype.

## 16. Relationship to existing MSEI controls

PR #13 remains an independent OPEN/DRAFT design proposal pending formal review. This work does not edit or supersede it. PR #8, #9, and #10 remain independent. EPIP remains proposed and unratified; N-01 remains `FIX_IMPLEMENTED_UNVERIFIED`; N-02 is not started; DOSA T01–T07 remain blocked under the existing Gate Ledger. No merge, deployment, finding closure, live test execution, or enforcement activation is authorized.

Revalidate live repository and gate status before any future operational action.

## 17. Change history

| Date | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial simulator design proposal | Proposed; no approval |

---
**Control statement:** The simulator models decisions; it does not make real decisions. Its outputs are evidence for review, never authority.
