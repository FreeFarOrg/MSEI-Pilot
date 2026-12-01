# MSEI N-01 Independent Verification Pack v0.1

**Repository:** `FreeFarOrg/MSEI-Pilot`  
**Remediation branch:** `fix/registry-integrity-v0.1.1-pr6`  
**Finding:** MSEI-N-001 / N-01 — caller-supplied system metadata injection  
**Evidence status:** CI test suite passed; independent verification pending  
**PR #6:** Must remain Draft, open, and unmerged

## 1. Verification question

Can a caller inject or override Registry-owned event envelope fields, specifically `registry_version`, `sequence`, `previous_hash`, or `record_hash`, through the `append_event` payload?

The remediation defines these names in `RESERVED_EVENT_FIELDS` and rejects any caller event containing one of them, including a null value.

## 2. Exact source under test

- **Tested code commit:** `3f26bbd9d463de2100e556ae04f6af95f0eb0b94`
- **Current evidence/register commit at pack creation:** `0342b5d9141de70e2046d6907374e38fa066f040`
- The tested code commit is an ancestor of the evidence/register commit. Commits after the tested code commit update audit documentation only; the verifier must confirm this with Git history and inspect the diff.
- **Fix commit:** `5d2d011cb83384ed49340dd7745203f61e490947`
- **Original regression-test commit:** `cb4349c9217f878059ec46ac1fb7be3d6aeaae8a`
- **Supplemental post-return mutation test commit:** `497dcfeaa497ca8dd8414d1e53d343b38d4232fa`
- **Supplemental baseline differential test commit:** `8ffa209c92414c1c98c358d3f6e2d6f62592987e`
- **CI full-history checkout commit:** `3f26bbd9d463de2100e556ae04f6af95f0eb0b94`

## 3. Successful CI evidence

- **Workflow:** DOSA Decision Registry validation
- **Run:** [#46696575566](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696575566)
- **Exact tested SHA:** `3f26bbd9d463de2100e556ae04f6af95f0eb0b94`
- **Event:** push to `fix/registry-integrity-v0.1.1-pr6`
- **Result:** success
- **Runner:** GitHub-hosted Ubuntu 26.04.1
- **Python:** CPython 3.12.16
- **Working directory:** `prototype/dosa-decision-registry`
- **Test command:** `python -m unittest discover -s tests -v`
- **Result:** 12 tests passed; schema validation step passed.

The run log explicitly records success for:
- `test_system_managed_fields_cannot_be_injected`
- `test_null_system_managed_fields_cannot_be_injected`
- `test_valid_event_metadata_is_generated_by_registry`
- `test_returned_event_mutation_does_not_change_persisted_bytes`
- `test_n01_red_green_against_pre_fix_implementation`
- Existing append/chain verification and tamper-detection tests.

## 4. Red/green differential evidence

The test `test_n01_red_green_against_pre_fix_implementation` loads the pre-fix Registry source from commit `a7f935a9e6135ae77483c85e2e53e23448b87789` using Git history available in the CI checkout.

It then:
1. submits a payload with caller-supplied `sequence=999` to the pre-fix implementation and verifies that the persisted record contains `sequence=999`;
2. submits the equivalent injection to the fixed implementation and verifies that `append_event` raises the reserved-system-managed-field error and creates no registry file.

This is a focused differential proof for the sequence injection path. It is not a full historical test-suite run against every reserved field.

## 5. Supplemental persisted-state test

The test `test_returned_event_mutation_does_not_change_persisted_bytes`:
1. appends a valid event;
2. captures the exact persisted file bytes and record hash;
3. mutates the returned in-memory object, including sequence, registry version, record hash, and reason;
4. verifies the persisted bytes remain identical;
5. re-reads the file and verifies system metadata and the hash chain.

This test covers post-return in-memory mutation. It does not claim protection against external filesystem modification, concurrent writers, repository administrator rewriting, or malicious storage access.

## 6. Failed CI attempt and resolution

- Earlier run [#46696439885](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696439885) failed in the differential test because `actions/checkout` used the default shallow history and could not resolve the pre-fix commit.
- The workflow was changed to `fetch-depth: 0`.
- The next run, #46696575566, passed all 12 tests and schema validation.

This failed attempt must remain in the evidence history; it must not be hidden or described as a successful run.

## 7. Required independent verifier procedure

The independent verifier must not rely solely on this pack or the developer's summary. The verifier should:

1. Independently fetch the repository and inspect commit ancestry from the fix commit through the exact tested commit.
2. Confirm that the current documentation-only commits do not change executable Registry code or test code relative to the tested SHA.
3. Inspect `registry.py` and the complete N-01 test additions.
4. Re-run the Registry tests from a clean checkout at the exact tested SHA.
5. Independently reproduce the pre-fix versus fixed sequence-injection comparison.
6. Confirm all four reserved keys and null-value injection cases are rejected.
7. Inspect persisted bytes and verify the resulting hash chain.
8. Review whether the post-return mutation test fully satisfies N01-T08 or whether an additional persistence-boundary test is needed.
9. Record verifier identity, runtime separation, exact commands, outputs, evidence digests, limitations, and a verdict of PASS, FAIL, or NOT_VERIFIABLE.

The verifier must be distinct from the fix author and must disclose any shared credentials, runtime, repository write access, or state.

## 8. Current governance state

- N-01 remains `FIX_IMPLEMENTED_UNVERIFIED` until independent verification is recorded.
- CI success is not independent verification and does not authorize closure.
- N-02 and N-03 must not begin before N-01 is independently accepted.
- PR #6 must remain Draft, open, and unmerged.
- No production, privileged automation, merge, or deployment authorization is granted.

## 9. Evidence links

- Successful CI run: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696575566
- Failed shallow-checkout attempt: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696439885
- Audit Finding Register: https://github.com/FreeFarOrg/MSEI-Pilot/blob/fix/registry-integrity-v0.1.1-pr6/docs/governance/audits/AUDIT-FINDING-REGISTER-v0.1.md
- Remediation branch: https://github.com/FreeFarOrg/MSEI-Pilot/tree/fix/registry-integrity-v0.1.1-pr6
