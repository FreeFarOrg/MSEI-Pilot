# REGISTRY-INTEGRITY-SPEC-v0.1.1
## DOSA Decision Registry integrity remediation specification

**Status:** Proposed implementation contract  
**Target:** `fix/registry-integrity-v0.1.1`  
**Findings:** N-01, N-02, N-03  
**Baseline:** `feature/dosa-decision-registry-v0.2`

## 1. Purpose and scope

This specification defines the required remediation of event-envelope field injection, JSONL record-boundary handling, and inconsistent validation between the Decision Registry and DOSA Governance Supervisor (DGS).

The implementation must preserve the existing registry hash algorithm and historical event bytes unless a separately approved migration explicitly says otherwise. This work does not authorize merge, production use, privileged automation, or changes to repository protection.

## 2. Baseline observations to verify during implementation

The baseline Registry implementation currently contains:
- Event construction using a dictionary merge in which caller-supplied fields can override system metadata.
- JSONL reading through text decoding and `splitlines()`.
- Sequence checks that compare values without explicitly rejecting Python booleans.
- JSON parsing without duplicate-key rejection.
- A schema declaring registry version `0.1.0` while the implementation emits `0.2.0`.
- JSONL write paths whose line-terminator literal must be verified; tests must distinguish an actual LF byte from the two literal characters backslash and `n`.

These are implementation observations, not permission to assume every reported finding is already fixed or that every path in PR #6 exists on this base branch.

## 3. N-01 — system-owned event metadata

### 3.1 Reserved fields

At minimum, caller payloads must not supply:
- `registry_version`
- `sequence`
- `previous_hash`
- `record_hash`

The implementation must maintain one explicit reserved-field definition. If the event contract adds other system-generated fields, they must be added to that definition.

### 3.2 Required behavior

1. Reject a payload containing any reserved key, regardless of its value, including `null`.
2. Do not silently strip or overwrite reserved fields.
3. Derive `registry_version` from the implementation's supported contract.
4. Derive `sequence` from the verified current event stream.
5. Derive `previous_hash` from the verified chain head or the genesis hash.
6. Compute `record_hash` only after the complete system-owned envelope has been constructed.
7. Validate the completed event before writing it.
8. Return a deterministic, documented error code for reserved-field injection.

The caller may provide only business/event payload fields permitted by the event schema.

## 4. N-02 — strict JSONL boundaries

### 4.1 Parsing

- Read registry bytes and split records only on byte LF (`0x0A`).
- Do not use Unicode `splitlines()` to identify JSONL record boundaries.
- Decode each complete record as UTF-8 and parse it as exactly one JSON object.
- Reject duplicate JSON keys at every nesting level.
- Reject blank records unless a separately versioned contract explicitly permits them.
- Preserve U+2028, U+2029, and U+0085 when they occur as JSON string content.
- A final record without a terminating LF may be accepted for backward compatibility only if it is otherwise a complete valid JSON object; the writer must always emit a terminating LF.
- Treat a truncated or malformed final record as an error. Never silently discard, repair, or rewrite it.
- Support CRLF input only by removing a single CR immediately preceding the LF delimiter; do not strip arbitrary content whitespace.

### 4.2 Writing

- Serialize each event as one compact UTF-8 JSON object.
- Append exactly one actual LF byte after each serialized record.
- Do not write the two literal characters `\\n` as a substitute for LF.
- Ensure append behavior does not concatenate a new record onto a prior unterminated record.
- A write failure must not be reported as a successful append.

### 4.3 Resource bounds

The implementation must define and enforce maximum registry bytes, maximum record bytes, and maximum record count before unbounded allocation. Limits must be documented and tested. A limit breach must produce a controlled failure without modifying the source registry.

## 5. N-03 — canonical validation contract

A shared validation module must be the single implementation used by the Registry and DGS wherever they validate the same event or chain.

Minimum rules:
- Event root must be a JSON object.
- Duplicate JSON keys are rejected.
- Schema version and registry version must agree with the supported contract.
- Integer fields require an exact integer and must reject booleans; `1.0` is not an integer for this contract.
- Sequence must be positive and contiguous.
- Event IDs must be non-empty strings and unique.
- Previous hash must equal the preceding verified record hash.
- Record hash must be a correctly formatted digest and match the canonical hash calculation.
- Unknown or missing required fields are rejected according to the versioned schema.
- Both consumers return equivalent accept/reject outcomes and stable reason codes for the shared conformance corpus.

The implementation must not create a circular import between Registry and DGS. The shared module should be placed in a neutral package location and imported by both consumers. If DGS is not present on the selected base branch, record that integration as a dependent follow-up rather than fabricating a path or claiming it is complete.

## 6. Schema and historical compatibility

The schema version mismatch must be resolved explicitly. Do not merely change the schema constant to make tests pass.

- Identify the actual deployed/event format and existing fixtures.
- Define whether the existing `0.2.0` event envelope is the canonical contract.
- Version the schema ID and registry version consistently.
- Preserve the existing canonical JSON and hash semantics for historical records.
- Add a compatibility test using an unchanged historical fixture and its expected hash.
- If historical data cannot be interpreted safely, stop and produce a migration proposal; do not rewrite it automatically.

## 7. Required deliverables

1. Reserved-field enforcement in event construction.
2. Byte-oriented JSONL reader and canonical writer.
3. Shared strict JSON parser and chain validator.
4. Version-aligned schema and runtime contract.
5. Unit, integration, adversarial, and historical-compatibility tests.
6. Root-level documented test command that works from a clean checkout.
7. Evidence report identifying commit, environment, commands, results, and artifact digests.

## 8. Acceptance gates

N-01, N-02, and N-03 are accepted only when all corresponding tests in `AUDIT-FINDING-ACCEPTANCE-TESTS-v0.1.md` pass, prior tests pass without regression, historical hash compatibility is demonstrated, and an independent verifier reproduces the selected results.

A passing test suite is not a production-readiness certification and does not authorize PR merge.
