# AUDIT-FINDING-ACCEPTANCE-TESTS-v0.1
## Acceptance and adversarial test contract

**Status:** Required test specification  
**Applies to:** Registry Integrity v0.1.1 and Audit Finding Lifecycle v0.1

## 1. Evidence required for every test run

Every run must identify:
- repository and exact commit SHA;
- runtime and operating-system/container version;
- Python and dependency versions;
- exact command and working directory;
- test ID and test-suite version;
- exit code and raw output;
- artifact identifier and SHA-256 digest;
- executor identity and role.

A PASS label without reproducible output is insufficient evidence.

## 2. N-01 — reserved event metadata

| Test ID | Scenario | Expected result |
|---|---|---|
| N01-T01 | Caller supplies `sequence` | Reject |
| N01-T02 | Caller supplies `registry_version` | Reject |
| N01-T03 | Caller supplies `previous_hash` | Reject |
| N01-T04 | Caller supplies `record_hash` | Reject |
| N01-T05 | Reserved key supplied with null value | Reject |
| N01-T06 | Valid payload without reserved keys | Append succeeds |
| N01-T07 | Multiple valid appends | Sequence and previous-hash chain are contiguous |
| N01-T08 | After append_event returns, caller mutates the returned event object (including Registry metadata and nested payload fields) | Persisted JSONL bytes, Registry-generated metadata, and the verified hash chain remain unchanged |


### N01-T08 clarification — persistence boundary

The previous wording, “before persistence,” was inconsistent with the append_event API contract. The function constructs the Registry-owned envelope, serializes and appends the record to the JSONL file, and only then returns the in-memory event object. A caller therefore cannot mutate the returned object before that same call has persisted it.

N01-T08 is consequently defined as a post-return mutation-isolation test: after append_event completes, the caller mutates the returned object. The persisted bytes, Registry-generated metadata, and hash chain must remain unchanged. This test does not claim protection against direct filesystem modification, concurrent writers, privileged storage access, or repository administrators rewriting history.

## 3. N-02 — JSONL boundary and encoding

| Test ID | Scenario | Expected result |
|---|---|---|
| N02-T01 | U+2028 inside JSON string | One valid record |
| N02-T02 | U+2029 inside JSON string | One valid record |
| N02-T03 | U+0085 inside JSON string | One valid record |
| N02-T04 | Several records containing these characters | Count and order preserved |
| N02-T05 | CRLF-delimited valid file | Accepted under documented compatibility rule |
| N02-T06 | Empty file | Valid empty registry; no execution authority implied |
| N02-T07 | Blank line between records | Controlled rejection |
| N02-T08 | Truncated final JSON record | Controlled rejection; file unchanged |
| N02-T09 | Final complete record without LF | Accepted only if backward-compatibility policy permits |
| N02-T10 | Writer output bytes | Every record ends in actual byte 0x0A |
| N02-T11 | Writer output does not end in literal backslash+n | No two-character `\\n` delimiter |
| N02-T12 | JSON string contains escaped newline | Record boundary remains intact |
| N02-T13 | Oversized registry or record | Controlled rejection before unbounded allocation |

## 4. N-03 — canonical validation

| Test ID | Scenario | Expected result |
|---|---|---|
| N03-T01 | `sequence=true` | Reject |
| N03-T02 | `sequence=false` | Reject |
| N03-T03 | `sequence=1.0` | Reject |
| N03-T04 | `sequence=1` with otherwise valid event | Accept |
| N03-T05 | Duplicate root JSON key | Reject |
| N03-T06 | Duplicate nested JSON key | Reject |
| N03-T07 | Incorrect previous hash | Reject |
| N03-T08 | Incorrect record hash | Reject |
| N03-T09 | Sequence gap or reordering | Reject |
| N03-T10 | Valid corpus event evaluated by Registry and DGS | Same outcome and reason semantics |
| N03-T11 | Invalid corpus event evaluated by Registry and DGS | Same rejection outcome and reason semantics |
| N03-T12 | Historical fixture with known digest | Original hash remains unchanged |

## 5. Audit Finding Lifecycle

| Test ID | Scenario | Expected result |
|---|---|---|
| AFL-T01 | Create finding with unique ID | Accept |
| AFL-T02 | Create duplicate finding ID | Reject |
| AFL-T03 | Attempt illegal state transition | Reject and record attempt |
| AFL-T04 | Developer attempts to close own finding | Reject |
| AFL-T05 | Close without fix commit | Reject |
| AFL-T06 | Close without test evidence | Reject |
| AFL-T07 | Close without independent verification | Reject |
| AFL-T08 | Developer and verifier resolve to same identity | Reject |
| AFL-T09 | Independent verification fails | Return to ASSIGNED |
| AFL-T10 | All closure gates pass for non-critical finding | Permit closure according to policy |
| AFL-T11 | Critical finding without owner decision | Reject closure |
| AFL-T12 | Critical finding with valid owner decision | Permit closure according to policy |
| AFL-T13 | Reopen a closed finding | Append REOPENED; preserve prior closure |
| AFL-T14 | Delete or rewrite historical lifecycle event | Chain verification fails |
| AFL-T15 | Evidence reference is missing or digest mismatches | Reject closure |
| AFL-T16 | Caller forges a role string | Reject unless trusted authorization layer validates identity |

## 6. Regression and integration

- Run all existing Registry tests from the documented repository-root command.
- Run all existing DGS tests on the DGS branch or integrated test environment.
- Run the shared validation corpus against both consumers.
- Trigger CI when Registry source, schema, shared validation, DGS adapter, or relevant tests change.
- Confirm the documented test command works from a clean checkout without undocumented PYTHONPATH workarounds.
- Verify that the Registry schema version and runtime version agree.
- Preserve historical event hashes and report any compatibility exception.

If DGS is not present on the remediation branch, mark DGS integration as BLOCKED/DEPENDENT; do not report the cross-consumer parity gate as passed.

## 7. Independent verification

The verifier must:
- obtain the exact commit and evidence independently;
- run selected tests without relying solely on developer summaries;
- verify evidence digests and provenance;
- inspect the implementation paths relevant to each finding;
- report PASS, FAIL, or NOT_VERIFIABLE for each acceptance criterion;
- disclose identity/runtime separation and any shared credentials or state.

## 8. Final acceptance rule

The package is accepted only if all mandatory tests pass, regression tests pass, historical compatibility is demonstrated, Registry/DGS parity is verified, lifecycle closure gates are enforced, and independent verification is recorded.

Acceptance of this package is limited to the tested scope. It does not certify all of MSEI as secure, production-ready, or authorized for automatic merge/deployment.
