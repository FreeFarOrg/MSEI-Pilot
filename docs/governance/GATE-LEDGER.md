# MSEI Central Gate Ledger

**Document ID:** MSEI-GATE-LEDGER-001  
**Version:** 0.1.1  
**Status:** Human Owner approved baseline; PR review and merge remain separate  
**Snapshot date:** 2026-12-02  
**Repository:** `FreeFarOrg/MSEI-Pilot`  
**Canonical path:** `docs/governance/GATE-LEDGER.md`

## 1. Purpose and authority

This ledger is the central register of stage-entry, review, ratification, verification, and merge-authorization gates for the MSEI pilot. It records the evidence required to pass each gate and the person or role authorized to approve it.

The ledger is a control record, not an approval by itself. A status of `READY_FOR_REVIEW`, a passing CI run, a PR review, or an evaluator verdict does not automatically authorize another gate, a merge, deployment, or finding closure.

GL-00 approval adopts version 0.1 at the exact commit recorded in the approval event. Version 0.1.1 records that decision and the accepted future architecture direction. PR review and merge of this documentation change remain separate controls. Existing project constraints remain in force.

## 2. Status vocabulary

| Status | Meaning |
|---|---|
| `NOT_STARTED` | Work/evidence collection has not started. |
| `IN_PROGRESS` | Work is underway; no passage is implied. |
| `PENDING_REVIEW` | Required evidence is assembled and awaiting the designated reviewer. |
| `PENDING_APPROVAL` | A named approval authority must make an explicit decision. |
| `BLOCKED` | A prerequisite is unmet; downstream work must not proceed. |
| `PASS` | Required evidence was inspected and the authorized approver recorded approval. |
| `FAIL` | Evidence demonstrates that the gate criteria are not met. |
| `NOT_VERIFIABLE` | Available evidence/access is insufficient to decide. |
| `SUPERSEDED` | Replaced by a newer, explicitly referenced gate record. |

Only the authorized approver may change a gate to `PASS`. Blank approval dates mean no approval has been recorded.

## 3. Central gate register

Snapshot is based on repository/PR state inspected on 2026-12-02. Roles are used where an individually assigned reviewer or owner has not been established; no person is inferred.

| Gate ID | Gate / controlled object | Accountable owner | Required evidence for passage | Current status | Approval date | Authorized passage authority |
|---|---|---|---|---|---|---|
| GL-00 | Adopt this central ledger | Human Owner | Explicit approval of MSEI-GATE-LEDGER-001 v0.1, exact commit reference, scope, and timestamp | PASS | 2026-12-02; GitHub decision comment #7327095279 | Human Owner |
| PR-08 | PR #8 — EPIP policy and evaluation schema | PR author / Maintainer prepares; designated independent reviewer reviews | Review of exact head commit `85e550869c701442a55f33f3da2ca67f1a80ded6`; CI results from GitHub; review comments resolved or dispositioned; explicit review decision | PENDING_REVIEW (OPEN, DRAFT, NOT MERGED) | — | Authorized PR reviewer; merge remains separately controlled |
| EPIP-01 | Formal ratification of EPIP v0.1 | Human Owner | Review of exact policy version and scope; explicit ratification event recording policy ID `MSEI-EPIP-001`, version, exact commit/blob, timestamp, and scope | PENDING_APPROVAL (PROPOSED, NOT RATIFIED) | — | Human Owner only |
| PR-09 | PR #9 — DOSA evaluator trust/independence design | PR author / Maintainer prepares; designated independent reviewer reviews | Review of exact head commit `a3cc8aae7414f96e3a9d5b872272aabaf540c051`; document integrity and scope review; explicit review decision | PENDING_REVIEW (OPEN, DRAFT, NOT MERGED) | — | Authorized PR reviewer; merge remains separately controlled |
| N01-E3 | N-01 independent evidence review | Human Owner assigns; Independent Verifier executes | Exact source/test artifact and commit; directly inspected repository/history, test suite, schema/fixtures, CI evidence; attributable E3 evaluation record with limitations | BLOCKED (N-01 remains FIX_IMPLEMENTED_UNVERIFIED) | — | Independent Verifier records verdict; Human Owner controls any finding-state change |
| N01-E4 | N-01 independent execution audit | Human Owner assigns; Independent Verifier executes | All E3 evidence plus independent retrieval and execution of prescribed tests/schema checks in verifier-controlled environment; raw attributable outputs; E4 evaluation record | BLOCKED (requires E3-capable evidence and independent execution) | — | Independent Verifier records verdict; Human Owner controls any finding-state change |
| DOSA-T01-T07 | DOSA test execution workstream | DOSA workstream owner; Human Owner controls entry | PR #8 disposition and formal EPIP ratification; approved test plan and exact schema/version; evidence capture plan; execution logs for each T01–T07 | BLOCKED (not authorized to execute yet) | — | Human Owner authorizes entry after both independent prerequisites pass |
| MERGE-CTRL | Any merge of PR #8, PR #9, or a downstream PR | Human Owner / Repository Maintainer | Explicit merge authorization for the specific PR; required independent review(s); CI and branch policy checks; all applicable gate IDs PASS; target/base/head SHA revalidated immediately before merge | BLOCKED unless separately authorized | — | Human Owner authorizes; Maintainer executes only the specific authorized merge |

## 4. Non-transitive gate dependencies

The following gates are independent and must never be treated as automatically passing one another:

1. PR-08 review does not ratify EPIP-01.
2. EPIP-01 ratification does not approve or merge PR #8.
3. PR-09 review does not approve PR #8 or ratify EPIP.
4. A PR merge does not close N-01.
5. A developer/CI result does not satisfy N01-E3 or N01-E4.
6. N01-E3 does not imply N01-E4; independent execution is an additional requirement.
7. PR approval, policy ratification, evaluation verdict, finding lifecycle state, and merge authorization are distinct decisions.

DOSA-T01-T07 remains blocked until both PR-08 has completed its required review/disposition and EPIP-01 has been explicitly ratified. The ledger does not authorize T01–T07 execution merely because one prerequisite passes.

## 5. Hard stop rules — no automatic progression or merge

- No automatic merge, auto-merge, merge queue action, or branch update may be enabled on the basis of this ledger.
- Do not merge PR #8 or PR #9 while their recorded state is OPEN/DRAFT and their formal review/authorization gates remain pending.
- Do not change PR state, base branch, head branch, reviewers, labels, or review decisions as a side effect of updating this ledger.
- A green CI status is evidence only for the workflow and commit actually tested; it is not policy ratification or merge authorization.
- No gate may pass by implication, silence, elapsed time, majority vote, or a downstream gate's approval.
- A gate passage must identify the exact evidence and artifact version/commit reviewed.
- Any material change to the artifact after review invalidates the affected approval until the changed subject is re-reviewed.
- If evidence is missing, contradictory, stale, or inaccessible, use `NOT_VERIFIABLE` or `BLOCKED`, never `PASS`.
- Finding status changes require their own explicit Human Owner decision and must not be inferred from PR or evaluation status.

## 6. Gate decision record

Every gate transition to `PASS`, `FAIL`, `NOT_VERIFIABLE`, or a formally approved deferral must be recorded with:

| Field | Requirement |
|---|---|
| Gate ID | Stable ID from Section 3 |
| Decision | Exact status from Section 2 |
| Decision owner | Identifiable authorized person/role |
| Decision timestamp | ISO 8601 timestamp with timezone |
| Subject binding | Exact commit SHA, document version/blob, or immutable evidence reference |
| Evidence references | Links/IDs for each inspected artifact and CI run |
| Rationale | Criteria-by-criteria basis; include limitations and dissent |
| Approval reference | Review ID, ratification event, or other attributable authorization |
| Supersedes | Prior decision ID, if applicable |

Do not backdate approvals. If an approval date is unknown, leave it blank until the authority records it.

## 7. Ledger maintenance protocol

1. Update the ledger only through a dedicated branch and reviewed pull request.
2. Never edit this file on the active head branch of PR #8 or PR #9.
3. Preserve prior decisions in a dated change-history section; do not silently overwrite an approval.
4. Before each update, re-fetch the relevant PR and artifact state. Record exact head SHAs.
5. A ledger editor may prepare a proposed status update but cannot approve their own gate unless separately authorized and independence requirements permit it.
6. After each accepted update, verify that PR #8 and PR #9 remain open and unmerged, and that no unrelated PR metadata was changed.
7. Keep this Markdown ledger as the human-readable source of truth for the MVP. Any future machine-readable mirror must be generated/validated against this record and must not become a second conflicting authority.

## 8. Current protected baseline

As inspected on 2026-12-02:

- PR #8: OPEN, DRAFT, NOT MERGED; head `feat/epip-evaluation-governance-v0.1`; head SHA `85e550869c701442a55f33f3da2ca67f1a80ded6`; base `fix/registry-integrity-v0.1.1-pr6`.
- PR #9: OPEN, DRAFT, NOT MERGED; head `docs/dosa-etir-design-001`; head SHA `a3cc8aae7414f96e3a9d5b872272aabaf540c051`; base `main`.
- EPIP v0.1: PROPOSED; not ratified.
- N-01: `FIX_IMPLEMENTED_UNVERIFIED`; no finding closure is recorded by this ledger.
- DOSA T01–T07: not authorized for execution until PR-08 review/disposition and EPIP ratification are both complete.

These are a dated snapshot, not live status. Revalidate against GitHub before making a decision.

## 9. Future architecture direction — governed State Machine (not yet implemented)

The Human Owner has accepted the architectural direction to evolve the ledger into a State Machine and, subsequently, the DOSA Governance Engine. This is a roadmap decision only; it does not authorize implementation, activation, or autonomous gate passage.

Minimum design invariants for the future engine:

1. **Closed transition model:** every gate has an explicit state set and an allow-listed transition table; unspecified transitions are denied.
2. **Precondition evaluation:** each transition declares machine-checkable preconditions and evidence predicates; missing, stale, contradictory, or unverifiable evidence blocks transition.
3. **Authorization binding:** approvals are attributable to an authorized principal/role, scoped to a gate and action, time-bound where appropriate, and bound to exact artifact/version/evidence identifiers.
4. **Separation of duties:** an agent that prepares evidence or proposes a transition cannot approve its own work where independence is required. Human-only decisions remain human-only.
5. **Non-transitive permissions:** passing one gate never implicitly passes another gate or grants merge, deployment, finding-closure, or execution authority.
6. **Append-only audit trail:** record the prior state, requested transition, evaluated predicates, evidence hashes/refs, actor, authorization, timestamp, decision, and reason. Corrections supersede records; they do not erase them.
7. **Fail-closed operation:** policy-engine outage, identity uncertainty, evidence retrieval failure, or evaluation error must block the transition rather than assume permission.
8. **Policy/version control:** every decision records the policy version and engine version used; policy changes require review and cannot retroactively rewrite prior decisions.
9. **Human override boundary:** any emergency override must be explicit, narrowly scoped, time-limited, attributable, reasoned, and independently auditable; no silent bypass.
10. **Shadow-mode rollout:** first run in observe-only mode against the human ledger, compare decisions, resolve discrepancies, then pilot enforcement on low-risk transitions before extending to development, audit, and deployment agents.

Suggested staged evolution: `Ledger v0.x (human-readable source of truth)` → `Transition Contract + machine-readable schema` → `Policy/Authorization service` → `Evidence registry + append-only audit log` → `DOSA Governance Engine` → `agent-wide enforcement`. The Markdown ledger remains the human-readable canonical record until a separately approved migration establishes a single authoritative source.

## 10. Change history

| Date (UTC) | Version | Change | Approval |
|---|---|---|---|
| 2026-12-02 | 0.1 | Initial central gate register and hard-stop rules; approved subject | Human Owner approval recorded in PR #10 comment #7327095279, bound to commit `da90db43d3d4d365fa99646189a5d69956690c15` |
| 2026-12-02 | 0.1.1 | Recorded GL-00 approval and added the future State Machine / DOSA Governance Engine architecture direction; no other gate status changed | Administrative synchronization of the GL-00 decision; not a new approval of downstream gates |

---
**Control statement:** This ledger records and constrains decisions; it does not grant itself authority. No stage, PR, finding, or deployment may advance solely because this document exists.
