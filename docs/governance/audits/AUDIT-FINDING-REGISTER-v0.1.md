# MSEI Audit Finding Register v0.1

**Status:** Initial tracking record; not yet backed by an enforced lifecycle engine  
**Repository:** `FreeFarOrg/MSEI-Pilot`  
**Remediation branch:** `fix/registry-integrity-v0.1.1-pr6`  
**Last reviewed:** 2026-12-01

## Governance rule

A finding is not closed because a developer reports it fixed. Closure requires:
1. a fix commit;
2. commit-bound regression evidence;
3. successful required tests;
4. independent verification by an identity distinct from the fix author;
5. owner decision where policy requires it.

This markdown register is a temporary human-readable index. It is not a tamper-proof event ledger and does not claim that the Audit Finding Lifecycle engine has been implemented.

## Findings

| Stable ID | Source | Summary | Severity | Current status | Fix commit | Test commit | Verification |
|---|---|---|---|---|---|---|---|
| MSEI-N-001 | Independent audit N-01 | Caller can override system-managed Registry metadata | High | FIX_IMPLEMENTED_UNVERIFIED | `5d2d011cb83384ed49340dd7745203f61e490947` | `cb4349c9217f878059ec46ac1fb7be3d6aeaae8a` | NOT_RUN |
| MSEI-N-002 | Independent audit N-02 | Unicode line separators can be misinterpreted as JSONL record boundaries | High | DETECTED | — | — | NOT_STARTED |
| MSEI-N-003 | Independent audit N-03 | Registry and DGS validation behavior can diverge; Boolean/float and duplicate-key handling inconsistent | Medium | DETECTED | — | — | NOT_STARTED |

## MSEI-N-001 — history

- **DETECTED:** Independent audit reported caller-controlled override of `sequence` and `registry_version`.
- **VALIDATED:** Source inspection on PR #6 head confirmed the event dictionary merge allows these two fields to be overridden. `previous_hash` is assigned after the merge; `record_hash` is computed afterward.
- **ASSIGNED:** Remediation assigned to Registry implementation.
- **FIX_SUBMITTED:** Reserved fields are now defined as `registry_version`, `sequence`, `previous_hash`, and `record_hash`. `append_event` rejects any caller payload containing one of these keys, including null values.
- **TESTS_ADDED:** Regression tests cover injection of all four fields, null values, and normal Registry-generated metadata.
- **CI_STATUS:** No GitHub Actions workflow run was returned for the implementation, test, or workflow commits at the time of this record. The test suite has not been executed in CI or independently in this session.
- **CURRENT_STATE:** FIX_IMPLEMENTED_UNVERIFIED. Do not mark as RETEST_PASSED, INDEPENDENT_REVIEW, or CLOSED.

## N-001 acceptance still required

- Execute all Registry tests from a clean checkout.
- Confirm new injection tests fail against the pre-fix implementation and pass against the fix.
- Confirm all existing valid-event tests pass.
- Verify persisted event metadata and hash chain remain valid.
- Have an independent verifier inspect the exact tested commit and reproduce the results.
- Record evidence provenance and owner decision if required.

## N-002 and N-003

No implementation changes have been made for these findings. They remain open. N-002 must be addressed in both Registry and DGS readers. N-003 must establish one shared strict parser/validator and prove equivalent outcomes across Registry and DGS.

## Change history

- Register initialized on remediation branch after N-001 code and regression-test changes.
- This document is a tracking aid, not a cryptographic signature, immutable log, or proof of actor identity.
