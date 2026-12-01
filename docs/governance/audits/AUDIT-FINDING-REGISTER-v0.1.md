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
| MSEI-N-001 | Independent audit N-01 | Caller can override system-managed Registry metadata | High | FIX_IMPLEMENTED_UNVERIFIED | `5d2d011cb83384ed49340dd7745203f61e490947` | `cb4349c9217f878059ec46ac1fb7be3d6aeaae8a`; `497dcfeaa497ca8dd8414d1e53d343b38d4232fa`; `8ffa209c92414c1c98c358d3f6e2d6f62592987e` | CI_PASS_12_TESTS; INDEPENDENT_REVIEW_PENDING |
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
- **SUPPLEMENTAL_TESTS:** Added `test_returned_event_mutation_does_not_change_persisted_bytes`, which mutates the returned event after append and verifies persisted bytes, system metadata, record hash, and chain validity remain unchanged. Added `test_n01_red_green_against_pre_fix_implementation`, which loads the pre-fix Registry source from commit `a7f935a9e6135ae77483c85e2e53e23448b87789`, demonstrates that it accepts injected `sequence=999`, and demonstrates that the fixed implementation rejects the same injection. Workflow checkout was changed to `fetch-depth: 0` so the baseline source is available in CI.
- **CURRENT_STATE:** `FIX_IMPLEMENTED_UNVERIFIED`. The current CI acceptance suite is green (12/12) and the red/green injection proof is recorded, but independent verification is still outstanding. Do not mark as `INDEPENDENT_VERIFIED` or `CLOSED`.

## N-01 acceptance still required

- Independent verifier must obtain exact commit `3f26bbd9d463de2100e556ae04f6af95f0eb0b94` and evidence independently, reproduce selected tests, inspect the implementation and red/green proof, and record an attributable review result.
- N01-T08 wording was corrected: append_event persists the record before returning the caller-owned object, so the valid test boundary is post-return mutation. The strengthened test mutates top-level Registry metadata and nested payload fields, then verifies persisted bytes and hash-chain integrity. The baseline differential test was made archive-reproducible by vendoring the exact pre-fix Registry source; it no longer requires Git history or git show. CI run #46724328785 passed 12/12 tests and validated the non-empty data/events.jsonl against the schema on exact commit de79b419fd18365f571b0590b9bab9b219390780. Independent verification remains pending.
- Record evidence provenance and owner decision if required.

## N-01-T08 clarification record

- Previous acceptance wording incorrectly said the caller mutates the returned object before persistence. This is impossible under the current synchronous append_event contract because persistence completes before the function returns.
- Corrected scenario: caller mutates the returned object after append_event completes; persisted bytes, system-managed metadata, nested payload values, and hash-chain validity remain unchanged.
- Strengthened regression test commit: `9cd36fb3bf488ae50d679a33295682110b1ea348`. GitHub Actions run [#46709756023](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46709756023) completed successfully against this exact SHA: 12 Registry tests passed, including `test_n01_t08_post_append_returned_object_mutation_isolation`; JSON Schema validation passed. Runtime: Ubuntu 26.04.1 / CPython 3.12.16. This is CI evidence, not independent verification.
- This clarification narrows the claim to in-memory returned-object isolation. It does not claim protection against filesystem tampering, concurrent writers, privileged storage access, or history rewriting.

## N-02 and N-03

No implementation changes have been made for these findings. They remain open. N-02 must be addressed in both Registry and DGS readers. N-03 must establish one shared strict parser/validator and prove equivalent outcomes across Registry and DGS.

## Change history

- Register initialized on remediation branch after N-01 code and regression-test changes.
- Updated after GitHub Actions run #33 to record the actual CI evidence and remaining acceptance gaps.
- This document is a tracking aid, not a cryptographic signature, immutable log, or proof of actor identity.


## Supplemental N-01 evidence package

- Final successful CI run: [#46696575566](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696575566)
- Tested commit: `3f26bbd9d463de2100e556ae04f6af95f0eb0b94`
- Earlier successful CI run before supplemental tests: [#46696219191](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696219191)
- Earlier failed attempt caused by shallow checkout: [#46696439885](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696439885)
- The branch includes the original N-01 implementation and test commits plus supplemental regression tests and full-history CI checkout.
- CI green is test evidence only; it is not independent verification, authorization to merge, or production-readiness certification.


## Latest self-contained auditor bundle

- Exact source/test commit: `de79b419fd18365f571b0590b9bab9b219390780`.
- Full Registry source, complete test source, pre-fix fixture and provenance, JSON Schema, event data and selected CI log evidence are embedded in [N-01 Auditor Evidence Bundle v0.3](N-01-AUDITOR-EVIDENCE-BUNDLE-v0.3.md).
- CI run [#46724328785](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46724328785), job `142917982840`, succeeded: 12/12 tests and schema validation of the non-empty event data.
- The differential test is now reproducible from the text bundle without Git history.
- Developer/CI evidence only; independent execution and verdict remain pending.


## EPIP classification — N-01 external auditor response

**Policy reference:** [EPIP v0.1](../EPIP-EVALUATION-PROVENANCE-AND-INDEPENDENCE-v0.1.md)  
**Classification:** E0 — document-only / access-limited review  
**Auditor verdict:** NOT_VERIFIABLE  
**Finding lifecycle state:** FIX_IMPLEMENTED_UNVERIFIED (unchanged)

The external auditor response available in the project states that the auditor could not retrieve or inspect the repository source, exact commits, complete test sources, Git history, or executable CI evidence. The auditor assessed only the supplied narrative/evidence description and correctly declined to verify implementation claims. Accordingly:

- This response is useful as a documentary challenge and as confirmation of an access/evidence limitation; it is not an E3 independent evidence review or E4 independent execution audit.
- The response does not establish a technical failure in the fix. It also does not verify the fix.
- Developer-side CI evidence remains separate: run [#46724328785](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46724328785) reports 12 tests passing and schema validation on exact source/test commit `de79b419fd18365f571b0590b9bab9b219390780`.
- The auditor's stable identity, exact evaluation timestamp, and a complete machine-readable evaluation record have not been established in the material currently indexed here. Do not invent these fields; capture them if/when the auditor provides an attributable record.
- E3 requires the auditor to inspect the exact source, tests, schema, data fixture, and CI evidence. E4 additionally requires independent execution and attributable raw output.

No closure, merge, deployment, or production-readiness decision follows from this classification.
