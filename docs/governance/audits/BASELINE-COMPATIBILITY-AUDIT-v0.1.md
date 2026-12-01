# BASELINE-COMPATIBILITY-AUDIT-v0.1
## Registry v0.2 and DGS PR #6 integration baseline

**Status:** Audit report — implementation gate  
**Audited repository:** `FreeFarOrg/MSEI-Pilot`  
**Registry base:** `feature/dosa-decision-registry-v0.2` at `51aff84438a695fe03dfcf4d52cede26dc8cf2f2`  
**DGS PR:** #6, head `596932c811bc29872b74bdecd214c88c92cc298d`  
**Report branch:** `fix/registry-integrity-v0.1.1-pr6`  
**Scope:** API, schema, JSONL format, validation parity, test and workflow integration.  
**Limitations:** Static source inspection and GitHub metadata inspection. No local execution of the current PR head was performed as part of this report.

## 1. Executive conclusion

The Registry-only base branch is not the correct implementation base for the N-01–N-03 remediation if the goal includes DGS parity: DGS exists on PR #6's head, not on the Registry base branch. A separate remediation branch has therefore been created from the exact PR #6 head, and the three previously drafted specifications have been copied to that branch.

The audit corrects several earlier observations:
- Registry API compatibility entry points and five-file GSC contract are present on PR #6 head, so the earlier API mismatch and README three-file mismatch apply to the base branch, not the current PR head.
- JSONL writing uses a real newline on PR #6 head, so the earlier literal `\\n` write defect is fixed there.
- Schema and Registry runtime both declare version `0.2.0` on PR #6 head.
- N-01 remains: caller-supplied `registry_version` and `sequence` can override system-generated metadata through dictionary merge order.
- N-03 remains in the Registry implementation: exact integer typing and duplicate-key rejection are not consistently enforced by the Registry.
- N-02 remains in both Registry and DGS readers: `str.splitlines()` is used to split records, so Unicode line separators can be treated as record boundaries.
- Registry and DGS still have separate validators. Their rules and parser behavior can diverge; a shared canonical validator is not yet implemented.

**Recommendation:** use this PR-head-derived branch for the remediation implementation. Keep PR #6 Draft and unmerged. Do not claim N-01–N-03 are fixed until code, adversarial tests, regression tests, and independent verification pass.

## 2. Branch and lineage decision

The Registry base branch is at `51aff84438a695fe03dfcf4d52cede26dc8cf2f2`. PR #6 targets that branch and has head `596932c811bc29872b74bdecd214c88c92cc298d`.

The earlier documentation branch `fix/registry-integrity-v0.1.1` was created from the Registry base and contains three specification documents. It does not contain DGS. A second branch, `fix/registry-integrity-v0.1.1-pr6`, has been created from the exact PR #6 head. The three specification documents were copied to this branch so that Registry and DGS can be changed and tested together without modifying PR #6.

## 3. Corrected compatibility findings

| ID | Finding | Evidence from inspected source | Assessment |
|---|---|---|---|
| BC-01 | API mismatch on Registry base | Base `registry.py` lacks `read_registry` and `load_gsc_artifact_bundle`; base tests import them | Confirmed on base; resolved on PR #6 head |
| BC-02 | JSONL writer line terminator | Base writes literal backslash+n; PR #6 head writes actual newline | Confirmed on base; resolved on PR #6 head |
| BC-03 | Schema/runtime version | Base schema is 0.1.0 while runtime emits 0.2.0; PR #6 head schema and runtime both use 0.2.0 | Confirmed on base; aligned on PR #6 head |
| BC-04 | GSC required-file contract | Base code requires five files; base README lists three; PR #6 head tests build the five-file fixture | Confirmed on base; PR #6 head tests align |
| BC-05 | Registry event metadata override | `row={...system fields..., **event, ...}` permits event keys to override `registry_version` and `sequence`; `previous_hash` is assigned after event merge | Confirmed on PR #6 head |
| BC-06 | Registry strict integer validation | `verify_chain` compares `row.get("sequence") != seq` without explicitly rejecting bool; Python treats `True == 1` | Confirmed on PR #6 head |
| BC-07 | Duplicate JSON keys in Registry | Registry uses ordinary `json.loads` without `object_pairs_hook` | Confirmed on PR #6 head |
| BC-08 | Unicode line separator handling | Registry `read_jsonl` and DGS `verify_registry` use text `splitlines()` | Confirmed on PR #6 head |
| BC-09 | Validator duplication | Registry `verify_chain` and DGS `verify_registry` implement separate parsing and validation logic | Confirmed; parity not guaranteed |
| BC-10 | CI trigger coverage | Registry workflow path filters cover Registry directory and its workflow; shared validation/DGS paths are not covered by this workflow | Needs integrated workflow design |
| BC-11 | Runtime matrix | Registry workflow uses Python 3.12; DGS workflow uses Python 3.11 | Intentional or accidental difference must be decided and documented |
| BC-12 | Historical data fixture | Registry `data/events.jsonl` is empty on the inspected base snapshot | No non-empty production/history fixture available in this branch to demonstrate historical compatibility |

## 4. N-01 — reserved system metadata

On PR #6 head, the Registry constructs an event envelope with a dictionary merge that permits the caller's event object to overwrite at least `registry_version` and `sequence`. The caller cannot overwrite `previous_hash` in the same expression because it is assigned after the merge, and `record_hash` is computed afterward. The defect must therefore be described precisely as caller override of selected system-owned fields, not every envelope field.

Required remediation:
1. Define reserved fields explicitly.
2. Reject any caller-supplied reserved field, including null values.
3. Build the envelope from validated business payload only.
4. Derive sequence and previous hash from a verified stream.
5. Compute record hash after envelope construction.
6. Validate the final event before append.
7. Add adversarial tests for every reserved field.

## 5. N-02 — JSONL byte boundaries

The PR #6 Registry writer has the correct actual newline terminator. However, the reader still calls `read_text(...).splitlines()`. The DGS adapter also decodes the complete file and uses `splitlines()`.

This creates a parser-boundary differential: U+2028, U+2029, and U+0085 can be treated as line boundaries by Python's Unicode line splitting even though JSONL record separation is the LF byte. The fix must be applied to both readers or, preferably, replaced by one shared byte-oriented reader.

Required remediation:
- Split raw bytes only on LF byte 0x0A.
- Decode each record independently as UTF-8.
- Define CRLF handling explicitly.
- Reject blank and malformed records with controlled errors.
- Define behavior for a final unterminated but otherwise complete record.
- Enforce size and record-count limits before unbounded allocation.
- Test U+2028, U+2029, U+0085 as string contents.

## 6. N-03 — canonical validation

The DGS adapter contains an `_unique_object` hook and explicitly rejects Boolean sequence values. The Registry parser and verifier do not implement equivalent rules. This is a concrete implementation divergence.

Required remediation:
- Extract duplicate-key JSON parsing and event/chain validation into a neutral shared module.
- Require exact integer semantics; reject bool and float.
- Use the same schema and semantic checks for Registry and DGS.
- Publish a shared valid/invalid conformance corpus and assert parity.
- Keep error codes stable and documented.
- Avoid circular imports.

The JSON Schema integer type alone is not a substitute for consistent Python runtime checks; all consumers must use the same semantic contract.

## 7. CI and historical compatibility

The existing PR workflows previously reported successful runs:
- Registry validation run: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46494249926
- DGS validation run: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46494249639

These are historical green runs associated with an earlier code snapshot. They are not evidence that the new remediation branch passes, and they must not be presented as current test results.

The integrated workflow must run when any of these paths change:
- Registry implementation, schema, and tests;
- shared validation module;
- DGS registry adapter and tests;
- relevant workflow files.

The test matrix must document supported Python versions. The current empty `events.jsonl` means historical compatibility must be established using a frozen synthetic fixture with a known hash and, if available, any archived real event artifact. Do not silently rewrite existing records.

## 8. Required implementation sequence

1. **N-01:** reserved-field rejection and safe envelope construction.
2. **N-02:** shared byte-oriented JSONL reader/writer contract; preserve canonical hash bytes.
3. **N-03:** shared strict parser and semantic chain validator.
4. Schema/runtime version conformance tests.
5. Integrated Registry + DGS tests and CI path filters.
6. Frozen historical hash fixture and compatibility report.
7. Independent retest of all findings.

Do not combine Audit Finding Lifecycle event schemas into the existing owner-decision event schema. Lifecycle events must be separately typed and versioned.

## 9. Acceptance gates

This baseline audit is accepted as a source-inspection report only. Implementation acceptance requires:
- N-01, N-02, N-03 adversarial tests passing;
- all existing Registry and DGS tests passing;
- Registry/DGS conformance parity;
- schema/runtime version alignment;
- historical fixture hash unchanged;
- clean-checkout test commands;
- CI coverage of all relevant paths;
- independent verifier reproducing results from exact commit.

No merge or production-readiness conclusion follows from this report.

## 10. Explicit limitations

- No local execution of the current PR #6 source was performed during this baseline source inspection.
- No live branch-protection change was made.
- The previous CI green runs are historical evidence only.
- The branch-protection endpoint previously showed the Registry base branch as unprotected; this remains a merge gate and is not changed by this remediation.
- A hash chain is tamper-evident, not a digital signature or immutable storage guarantee.
