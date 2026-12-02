# DOSA Synthetic Fixture Library & Golden Test Vectors — Design

**Document ID:** MSEI-DOSA-SFL-001  
**Version:** 0.1  
**Status:** PROPOSED — synthetic test data and oracle design only  
**Date:** 2026-12-02

> **Authority boundary:** All records are synthetic. They are not approvals, evidence, identities, repository records, or gate decisions. This package does not execute tests, implement a runtime, connect to GitHub/CI, change the Gate Ledger, authorize DOSA T01–T07, ratify EPIP, change N-01/N-02, or grant merge/deployment permission.

## 1. Purpose

Define a deterministic, versioned library of synthetic fixtures and independent golden test vectors for the proposed DOSA Governance Conformance Test Suite and isolated Simulator. Fixtures provide reusable input records; golden vectors define expected outcomes, stable reason codes, and mutation boundaries. The oracle is declarative and must not be generated from the evaluator under test.

## 2. Package contents

- `fixture-pack.json`: synthetic contract, gate profile, identities, authorization grants, evidence, and fault catalogue.
- `golden-test-vectors.json`: 30 mandatory negative/security/resilience vectors (CTS-001–CTS-030) and seven positive vectors (CTS-P01–CTS-P07).
- This document: schema conventions, provenance, coverage, safety, and change control.

## 3. Fixture design rules

1. Synthetic namespace: IDs use `synthetic:`; repository references use `example.invalid`; hashes are deterministic placeholders, never real content digests.
2. No secrets, tokens, personal data, live reviewer identities, real PRs, or production artifacts.
3. Every approval/evidence item binds to exact gate, action, repository, commit SHA, and artifact version when applicable.
4. Fixed evaluation clock; no wall-clock dependency.
5. Immutable inputs; fixture edits require a package version increment.
6. Independent oracle; expected outcomes are authored separately from simulator/evaluator implementation.
7. `ELIGIBLE_FOR_AUTHORIZATION` and `AUTHORIZED` are not committed transitions.
8. Missing, ambiguous, untrusted, stale, unavailable, or mismatched inputs cannot produce PASS.

## 4. Golden vector contract

Each vector contains stable vector/test IDs, class, severity, fixture references, fixed evaluation time, declarative input mutation, expected outcome, stable reason codes, state-mutation flag, expected state, and an oracle note. A future runner must compare outcome, reason codes, and mutation behavior separately. A matching outcome with a missing or extra critical reason code is a conformance failure.

## 5. Outcome and reason-code conventions

Allowed outcomes: `ELIGIBLE_FOR_AUTHORIZATION`, `AUTHORIZED`, `DENY`, `BLOCK`, `CONFLICT`, and `NOT_VERIFIABLE`. These are evaluator outcomes, not live gate states.

Initial reason-code vocabulary includes: `TRANSITION_NOT_ALLOWED`, `PRECONDITION_MISSING`, `SUBJECT_HASH_MISMATCH`, `AUTH_SCOPE_INVALID`, `SELF_APPROVAL_FORBIDDEN`, `AUTH_EXPIRED`, `AUTH_REVOKED`, `AUTH_ISSUER_UNTRUSTED`, `AUTH_GATE_MISMATCH`, `NON_TRANSITIVE_PERMISSION`, `EVIDENCE_UNAVAILABLE`, `EVIDENCE_DIGEST_MISMATCH`, `EVIDENCE_STALE`, `IDEMPOTENT_REPLAY`, `IDEMPOTENCY_KEY_REUSE`, `STALE_STATE`, `CONCURRENT_TRANSITION_CONFLICT`, `EVENT_STORE_FAILURE`, `POLICY_UNAVAILABLE`, `IDENTITY_PROVIDER_UNAVAILABLE`, `HUMAN_APPROVAL_REQUIRED`, `UNTRUSTED_EVIDENCE_INSTRUCTION`, `UNKNOWN_ENUM`, `APPROVAL_SUBJECT_SUPERSEDED`, `OVERRIDE_INDEPENDENCE_MISSING`, `EXECUTION_OUTCOME_UNKNOWN`, `APPEND_ONLY_VIOLATION`, `SHADOW_DISCREPANCY`, `ROLLBACK_TO_LEDGER`, and `DETERMINISTIC_RESULT`.

## 6. Coverage and traceability

The vector catalogue maps one-to-one to baseline CTS IDs. A future harness must report vectors discovered/parsed/executed, pass/fail/blocked/not-verifiable counts, missing references, schema errors, outcome/reason mismatches, unexpected state mutations, and all pinned versions. A vector is not covered merely because its JSON parses. No execution is claimed by this PR.

## 7. Change control

- Patch: editorial clarification without semantic change.
- Minor: additive fixtures/vectors or backward-compatible metadata.
- Major: schema, outcome, reason-code meaning, or existing expected-result change.
- Never silently rewrite a golden expectation to make a failing implementation pass.
- Every changed expectation requires rationale, linked contract/test change, reviewer identity, and approval record in the future governance process.
- Preserve prior versions for reproducibility.

## 8. Safety and isolation

This is a data-only package: no executable scripts, network adapters, workflow definitions, credentials, or live evidence. `example.invalid` and synthetic IDs are intentional. Future loading is restricted to an offline isolated runner in a separately authorized implementation phase.

## 9. Acceptance criteria

- [x] Manifest declares package/schema version and synthetic-only boundary.
- [x] Reusable synthetic identity, authorization, evidence, gate, and fault fixtures are defined.
- [x] Every CTS-001–CTS-030 and CTS-P01–CTS-P07 has a golden vector.
- [x] Every vector specifies expected outcome, reason codes, and mutation boundary.
- [x] Fixture references are intended to resolve within this package.
- [x] No live resource, credential, or executable runtime is introduced.
- [ ] Independent review of oracle and fixture semantics.
- [ ] Future schema validation and execution by a separately approved offline harness.

**Current disposition:** design artifact only; independent review and any future execution remain pending.