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
| MSEI-N-001 | Independent audit N-01 | Caller can override system-managed Registry metadata | High | FIX_IMPLEMENTED_UNVERIFIED | `5d2d011cb83384ed49340dd7745203f61e490947` | `cb4349c9217f878059ec46ac1fb7be3d6aeaae8a` | CI_PARTIAL_PASS; ACCEPTANCE_GAPS; INDEPENDENT_REVIEW_PENDING |
| MSEI-N-002 | Independent audit N-02 | Unicode line separators can be misinterpreted as JSONL record boundaries | High | DETECTED | — | — | NOT_STARTED |
| MSEI-N-003 | Independent audit N-03 | Registry and DGS validation behavior can diverge; Boolean/float and duplicate-key handling inconsistent | Medium | DETECTED | — | — | NOT_STARTED |

## MSEI-N-001 — history

- **DETECTED:** Independent audit reported caller-controlled override of `sequence` and `registry_version`.
- **VALIDATED:** Source inspection on PR #6 head confirmed the event dictionary merge allows these two fields to be overridden. `previous_hash` is assigned after the merge; `record_hash` is computed afterward.
- **ASSIGNED:** Remediation assigned to Registry implementation.
- **FIX_SUBMITTED:** Reserved fields are now defined as `registry_version`, `sequence`, `previous_hash`, and `record_hash`. `append_event` rejects any caller payload containing one of these keys, including null values.
- **TESTS_ADDED:** Regression tests cover injection of all four fields, null values, and normal Registry-generated metadata. The test commit is `cb4349c9217f878059ec46ac1fb7be3d6aeaae8a`.
- **CI_EXECUTION:** GitHub Actions workflow run [#33](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46618597984) completed successfully on 2026-12-01. Exact tested commit: `a4595fab9fe1ca257fa061ec2d45d0f39eaa379f`; branch: `fix/registry-integrity-v0.1.1-pr6`; job: `validate` (job ID `142542079422`). The tested commit contains the fix and test commits as ancestors. The current branch head `067bafaf487aef58361db79eef2a4750cc42b0c5` is a direct child of the tested commit and adds only this finding-register document.
- **CI_ENVIRONMENT:** GitHub-hosted Ubuntu 26.04 runner; CPython 3.12.16; command `python -m unittest discover -s tests -v`; working directory `prototype/dosa-decision-registry`.
- **CI_RESULT:** 10 Registry tests ran and passed (`Ran 10 tests`, `OK`). The output explicitly shows these N-01 tests passing: `test_system_managed_fields_cannot_be_injected`, `test_null_system_managed_fields_cannot_be_injected`, and `test_valid_event_metadata_is_generated_by_registry`. Existing append/chain verification and tamper-detection tests also passed. The JSON Schema validation workflow step completed successfully.
- **ACCEPTANCE_GAPS:** The current suite does not separately exercise acceptance test N01-T08 (mutating returned metadata and confirming persisted bytes remain unchanged). The required red/green demonstration against the pre-fix implementation has not been recorded. The CI run proves the committed suite passed on the tested commit; it does not by itself prove every acceptance criterion or independent verification.
- **CURRENT_STATE:** `FIX_IMPLEMENTED_UNVERIFIED`. Keep this status until the remaining N-01 acceptance evidence is completed and an independent verifier reviews the exact tested source and evidence. Do not mark as `INDEPENDENT_REVIEW` or `CLOSED`.

## N-01 acceptance still required

- Add and execute an explicit N01-T08 regression test for mutation of the returned row after append, confirming the persisted event bytes and hash remain unchanged.
- Demonstrate that the injection regression tests fail against the pre-fix implementation and pass against the fixed implementation, or document a technically equivalent reproducible red/green proof.
- Have an independent verifier obtain the exact commit and evidence independently, reproduce selected tests, inspect the implementation, and record a signed or otherwise attributable review result.
- Record evidence provenance and owner decision if required.

## N-02 and N-03

No implementation changes have been made for these findings. They remain open. N-02 must be addressed in both Registry and DGS readers. N-03 must establish one shared strict parser/validator and prove equivalent outcomes across Registry and DGS.

## Change history

- Register initialized on remediation branch after N-01 code and regression-test changes.
- Updated after GitHub Actions run #33 to record the actual CI evidence and remaining acceptance gaps.
- This document is a tracking aid, not a cryptographic signature, immutable log, or proof of actor identity.
