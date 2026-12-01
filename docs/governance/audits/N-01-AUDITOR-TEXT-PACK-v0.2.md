# MSEI N-01 — Self-Contained Independent Auditor Text Pack v0.2

Repository: FreeFarOrg/MSEI-Pilot
Branch: fix/registry-integrity-v0.1.1-pr6
Finding: MSEI-N-001 / N-01 — caller-supplied Registry metadata injection
Purpose: Independent audit without requiring a ZIP attachment
Governance: PR #6 remains OPEN, DRAFT, UNMERGED. Do not merge, deploy, close findings, or start N-02/N-03.

## 1. Audit task

Independently verify the N-01 remediation at the exact tested commit identified below. Review source, tests, acceptance contract, Git history, and CI evidence. If repository access is available, fetch the exact commit and compare the files. If not, report precisely which checks are possible from this self-contained text and which remain NOT_VERIFIABLE.

Do not claim execution if you only inspect this report. Do not modify the repository. Do not close N-01.

## 2. Vulnerability

The original append_event implementation merged caller data with system metadata such that at least registry_version and sequence could be overridden by caller input. previous_hash was assigned after the merge and record_hash calculated afterward; do not claim all four were directly injectable through the original merge.

The remediation reserves registry_version, sequence, previous_hash, and record_hash, and rejects any caller payload containing any of these keys, including keys whose value is None.

## 3. Remediation source excerpt

    RESERVED_EVENT_FIELDS = frozenset({
        'registry_version', 'sequence', 'previous_hash', 'record_hash'
    })

    def append_event(path, event):
        if not isinstance(event, dict):
            raise ValueError('Event payload must be an object.')
        injected = RESERVED_EVENT_FIELDS.intersection(event)
        if injected:
            names = ', '.join(sorted(injected))
            raise ValueError(f'Reserved system-managed event field(s): {names}.')
        # Remaining validation occurs before the event is written.
        # Registry creates sequence/version/previous_hash, computes record_hash,
        # writes the JSONL record, and only then returns the event object.

This excerpt is an aid, not a substitute for checking exact source provenance.

## 4. N01-T08 — corrected acceptance boundary

The previous wording said: Caller attempts to mutate returned metadata before persistence. That was inconsistent with the synchronous API: append_event persists the JSONL record before returning the in-memory object. A caller cannot mutate the returned object before that same invocation has persisted it.

Corrected N01-T08:
- Scenario: After append_event returns, the caller mutates the returned event object, including Registry-managed metadata and nested payload fields.
- Expected: Persisted JSONL bytes, Registry-generated metadata, nested persisted payload values, and the verified hash chain remain unchanged.

This is strictly a post-return mutation-isolation claim. It does not establish protection against direct filesystem modification, concurrent writers, privileged storage access, or repository administrators rewriting Git history.

## 5. Updated test

Test name: test_n01_t08_post_append_returned_object_mutation_isolation

The test appends a valid event and captures persisted bytes. It then mutates sequence, registry_version, previous_hash, record_hash, reason, source.ref, actor.role, and scope.effect on the returned object. It verifies byte-for-byte persistence equality, original Registry metadata, original nested payload values, and valid hash-chain integrity.

Full test file:
https://github.com/FreeFarOrg/MSEI-Pilot/blob/fix/registry-integrity-v0.1.1-pr6/prototype/dosa-decision-registry/tests/test_registry.py

## 6. Other N-01 tests

- test_system_managed_fields_cannot_be_injected: all four reserved keys with non-null values are rejected.
- test_null_system_managed_fields_cannot_be_injected: all four reserved keys with null values are rejected.
- test_valid_event_metadata_is_generated_by_registry: Registry metadata is generated on valid append.
- test_n01_red_green_against_pre_fix_implementation: compares baseline and fixed behavior for sequence=999. This differential proof covers sequence injection specifically, not all four keys on the old implementation.
- Existing append/chain, tampering, duplicate ID, malformed action, empty registry, and GSC read-only tests remain in the suite.

## 7. Commit and CI evidence

Previous tested code commit: 3f26bbd9d463de2100e556ae04f6af95f0eb0b94
Previous successful CI: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46696575566
That run tested 12 tests and passed schema validation. It does NOT test the N01-T08 wording/test update in this pack.

Updated test/source commit: 9cd36fb3bf488ae50d679a33295682110b1ea348
Updated CI run: #46709756023
CI URL: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46709756023
CI job ID: 142865684589
CI conclusion: SUCCESS
Observed test result: 12 tests passed; the renamed N01-T08 mutation-isolation test passed; schema-validation step passed.
Runtime: GitHub-hosted Ubuntu 26.04.1; CPython 3.12.16
Command: python -m unittest discover -s tests -v
Working directory: prototype/dosa-decision-registry
Checkout verification: workflow log shows checked-out branch head and exact SHA 9cd36fb3bf488ae50d679a33295682110b1ea348.

The CI run verifies the updated commit. It is not independent verification. The independent auditor must still obtain and inspect the exact commit and independently reproduce the relevant tests before issuing a final verdict.

## 8. Required independent procedure

1. Obtain the updated branch and exact tested commit independently.
2. Verify Git ancestry and ensure CI tested the exact source/test commit.
3. Inspect the complete append_event function and all N-01 tests.
4. Run from a clean checkout: cd prototype/dosa-decision-registry && python -m unittest discover -s tests -v
5. Verify the four reserved keys and four null cases are rejected.
6. Reproduce the baseline differential test.
7. Inspect persisted bytes and hash-chain validity after N01-T08 top-level and nested mutations.
8. Inspect actual CI workflow logs and schema-validation result.
9. Record identity, model/runtime, execution environment, exact commands, outputs, and any shared credentials/state.
10. Return PASS, CONDITIONAL_PASS, FAIL, or NOT_VERIFIABLE with a criterion-by-criterion matrix.

A model/provider name difference alone does not establish independence. If no independent test execution occurred, say so.

## 9. Required verdict format

- Primary verdict: PASS / CONDITIONAL_PASS / FAIL / NOT_VERIFIABLE
- Exact source commit reviewed:
- Exact test commit:
- CI run ID and conclusion:
- Independent clone/fetch: Yes / No
- Tests independently executed: Yes / No / Partial
- N01-T08: PASS / FAIL / NOT_VERIFIABLE
- Material gaps:
- Recommendation: progress to independent verification / additional remediation / retain FIX_IMPLEMENTED_UNVERIFIED

## 10. Governance state

N-01 remains FIX_IMPLEMENTED_UNVERIFIED until a credible independent verification report is received and reviewed. CI success is not independent verification and does not authorize closure.

N-02 and N-03 remain untouched and must not start before N-01 is independently accepted. PR #6 remains open, draft, and unmerged.