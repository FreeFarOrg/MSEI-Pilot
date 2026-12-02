# Synthetic Fixture Library & Golden Test Vectors — Design

**Document ID:** MSEI-DOSA-SFGV-001  
**Version:** 0.1  
**Status:** PROPOSED — synthetic data artifacts only; no test execution  
**Parent design:** PR #15 / MSEI-DOSA-GCTS-001 and MSEI-DOSA-GSIM-001  

## Purpose
Provide a versioned, deterministic, synthetic-only data corpus for future offline validation of the proposed DOSA Governance State Machine. Fixtures describe controlled input conditions; golden vectors define independently reviewable expected outcomes. Neither is executable authority.

## Deliverables
- `fixtures/v0.1/fixture-set.json`: reusable synthetic identities, gate states, authorization/evidence variants, failure injection, and safety metadata.
- `golden/v0.1/golden-vectors.json`: expected outcomes and stable reason-code expectations mapped to CTS-001–CTS-030 and CTS-P01–CTS-P07.
- `schemas/fixture-set.schema.json`: structural contract for the fixture-set envelope.
- `schemas/golden-vectors.schema.json`: structural contract for golden-vector records.

## Data model and rules
1. Every fixture and vector has a stable, unique ID; IDs are never recycled.
2. All identities use the `synthetic:` namespace; all repositories use reserved `.invalid` domains; hashes are deterministic placeholders, not evidence digests of real artifacts.
3. The fixed clock is injected by a future harness; fixture evaluation MUST NOT read wall-clock time.
4. Fixtures are immutable within a released version. Corrections create a new fixture ID or version and preserve the old record.
5. Golden expected results are maintained separately from any future evaluator implementation. The implementation MUST NOT generate or silently update its own oracle.
6. Every vector maps to one or more requirements/tests and identifies fixture, expected outcome, reason codes, state-mutation expectation, and external-side-effect prohibition.
7. A skipped, blocked, or unexecuted vector is never a pass.
8. State mutation values such as `SIMULATOR_CONTRACT_ONLY` refer only to disposable in-memory simulation; they never authorize real gate changes.

## Coverage baseline
- 30 mandatory conformance IDs and 7 positive-path IDs are represented.
- Fixture classes: positive, negative, schema-negative, resilience, concurrency, protocol, adversarial, recovery.
- Required future coverage: requirement, transition-edge, principal-role/action, evidence predicate, fault mode, replay/idempotency, and state-mutation coverage.

## Review checklist
- [ ] Every vector's expected outcome agrees with the approved contract version.
- [ ] Reason codes are stable and have a canonical registry.
- [ ] Positive vectors prove the system does not simply deny everything.
- [ ] Negative vectors detect false-allow paths.
- [ ] Fixtures contain no real credentials, identities, repository identifiers, PRs, or evidence.
- [ ] Oracle is reviewed by someone other than its author/implementation owner.
- [ ] Schema compatibility and versioning rules are documented.

## Limitations and unresolved items
The State Machine specification in PR #13 remains a proposal and has not been independently approved. Some conformance-suite scenarios are intentionally abstract; the golden vectors therefore provide a proposed baseline oracle, not a normative final answer. In particular CTS-026, CTS-027, CTS-028 and CTS-029 need more precise event/execution lifecycle definitions before implementation. This PR does not freeze the contract or authorize a simulator runtime, harness, CI, live data import, GitHub integration, policy activation, or test execution.

## Governance boundary
PR #13 and PR #15 remain independent and untouched. No live MSEI gate, Gate Ledger, PR, CI, credential, or deployment resource is accessed or modified. No EPIP ratification, N-01 change, N-02 start, DOSA T01–T07 authorization, merge permission, or deployment permission is granted.
