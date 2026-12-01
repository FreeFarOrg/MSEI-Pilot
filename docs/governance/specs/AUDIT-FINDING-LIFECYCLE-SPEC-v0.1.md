# AUDIT-FINDING-LIFECYCLE-SPEC-v0.1
## MSEI Audit Finding Lifecycle

**Status:** Proposed governance and data contract  
**Policy owner:** Human Owner  
**Workflow supervisor:** DOSA Governance Supervisor  
**Event store:** DOSA Decision Registry

## 1. Purpose

Every audit finding must have a stable identity, accountable owner, state history, remediation evidence, retest result, and independent verification record. A developer's statement that a finding is fixed is never sufficient to close it.

Closing a finding is not equivalent to approving a pull request, accepting project risk, authorizing deployment, or granting privileges.

## 2. Core invariants

1. A finding ID is unique and stable for the life of the finding.
2. Every state transition is a new append-only event.
3. Historical events are never silently edited or deleted.
4. The developer who supplied the fix cannot independently verify that fix.
5. A finding cannot be closed without commit-bound test evidence and independent verification.
6. Critical findings require an explicit Human Owner decision during the pilot.
7. Reopening preserves the previous closure and all prior evidence.
8. An unavailable or unverifiable evidence source blocks closure.
9. LLM-generated conclusions are claims until supported by verifiable evidence.
10. No lifecycle event itself grants permission to merge or deploy.

## 3. State model

| State | Meaning |
|---|---|
| DETECTED | Finding recorded from an audit or monitoring source |
| VALIDATED | Finding reproduced or otherwise independently substantiated |
| ASSIGNED | Remediation owner and scope assigned |
| FIX_SUBMITTED | Fix commit and developer evidence submitted |
| RETEST_PASSED | Required automated retests passed |
| INDEPENDENT_REVIEW | Independent verification is pending or underway |
| OWNER_REVIEW | Owner decision required by severity or policy |
| CLOSED | All closure gates satisfied |
| REJECTED | Finding was assessed as invalid, with rationale and evidence |
| REOPENED | Previously closed finding is again considered active |

Allowed transitions:
- DETECTED → VALIDATED or REJECTED
- VALIDATED → ASSIGNED
- ASSIGNED → FIX_SUBMITTED
- FIX_SUBMITTED → RETEST_PASSED or ASSIGNED
- RETEST_PASSED → INDEPENDENT_REVIEW
- INDEPENDENT_REVIEW → OWNER_REVIEW or CLOSED
- OWNER_REVIEW → CLOSED or ASSIGNED
- CLOSED → REOPENED
- REOPENED → VALIDATED or ASSIGNED

Any other transition must be rejected and recorded as a denied transition attempt. A failed retest returns the finding to ASSIGNED; it must not erase the submitted fix history.

## 4. Finding record

Minimum fields:
- `finding_id`
- `source_audit_id`
- `title`
- `description`
- `severity`
- `affected_component`
- `reproduction_steps`
- `status`
- `created_at`
- `assigned_to`
- `target_commit`
- `fix_commit`
- `test_suite_version`
- `evidence_refs`
- `independent_verifier_id`
- `verification_result`
- `owner_decision_ref`
- `closed_at`
- `reopened_from`

Fields describing current state are projections of the event history. The event history is authoritative; mutable summaries are rebuildable views.

## 5. Event vocabulary

The initial event vocabulary is:
- `FINDING_CREATED`
- `FINDING_VALIDATED`
- `FINDING_REJECTED`
- `FINDING_ASSIGNED`
- `FIX_SUBMITTED`
- `RETEST_COMPLETED`
- `INDEPENDENT_VERIFICATION_COMPLETED`
- `OWNER_DECISION_RECORDED`
- `FINDING_CLOSED`
- `FINDING_REOPENED`

Every event must carry a schema version, finding ID, actor identity reference, timestamp, prior-event linkage where applicable, evidence references, and a reason or outcome. Event-specific required fields must be validated by a versioned schema.

## 6. Closure policy

A finding may enter CLOSED only if all applicable gates are true:

1. Finding identity, severity, and affected component are recorded.
2. A fix commit is identified.
3. The test that reproduced the original failure is present where technically feasible.
4. Required fix, regression, and security tests pass.
5. Test output identifies the exact commit and test-suite version.
6. Evidence references resolve to retrievable artifacts with verified integrity and provenance.
7. Independent verifier identity differs from the fix author and has no write permission to the code under review.
8. The verifier records PASS, scope, limitations, and evidence references.
9. No required test or material finding remains unresolved.
10. For critical findings in the pilot, an explicit owner decision is recorded.

A developer may submit a fix and supporting claims, but cannot issue the independent verification event or closure event.

## 7. Separation of duties

| Role | Permitted lifecycle actions |
|---|---|
| Audit Agent | Create finding; submit evidence |
| Developer Agent | Submit fix and developer test evidence |
| Test Agent | Execute tests and publish raw results |
| Independent Verifier | Inspect source and evidence; issue verification result |
| DGS Supervisor | Check transition rules and evidence completeness; report |
| Human Owner | Set policy, resolve exceptions, approve critical closure |

Role names supplied by a caller are not authentication. The implementation must resolve actor identity and permissions from a trusted authorization boundary. Until that exists, lifecycle actions are a non-production prototype and must not be treated as secure authorization.

## 8. Evidence provenance

Each evidence reference should resolve to:
- immutable artifact or content identifier;
- SHA-256 digest;
- producing actor and runtime identity;
- source commit and repository;
- exact command or workflow run;
- environment and dependency versions;
- start/end timestamps;
- exit status and raw output location;
- independent retrieval or verification status.

A digest establishes byte integrity relative to a known digest; it does not, by itself, prove who produced the artifact or whether the test was meaningful.

Sensitive evidence must remain in an appropriately restricted store. Public GitHub records should contain only safe references and non-sensitive metadata.

## 9. Registry integration

The first MVP uses Decision Registry event storage rather than a new database. Finding events must use a distinct event type and a versioned schema. Existing decision-event semantics must not be overloaded or silently changed.

The lifecycle projection must be rebuildable from the append-only event stream. If the Registry cannot guarantee the required append-only and validation properties, lifecycle closure must remain disabled.

## 10. Management metrics

Verified Remediation Rate (VRR) is:

`VRR = independently verified closed findings / findings eligible for closure in the reporting cohort`

Report VRR alongside reopened count, overdue count, median remediation time, severity distribution, and number of closures lacking independently reproducible evidence. Do not use VRR alone as a quality score or incentive target.

## 11. Acceptance

The lifecycle is accepted only when unauthorized transitions are rejected, developer self-closure is impossible, closure requires commit-bound evidence and independent verification, critical closure requires owner decision, reopening preserves history, and all behavior is covered by executable tests.
