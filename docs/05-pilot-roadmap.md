# MSEI-Pilot — Implementation Roadmap

## Phase 0 — Public repository foundation
**Status:** In progress

- [x] Confirm canonical organization repository.
- [x] Make the canonical repository public.
- [x] Initialize repository with a minimal root README.
- [x] Create isolated foundation branch and draft Pull Request.
- [x] Align project documents with public visibility.
- [ ] Decide project license and contribution/IP terms.
- [ ] Verify exact repository security and branch protection rules.
- [ ] Review Git history for accidental secrets or sensitive data.

**Exit condition:** project scope, roles, architecture, evaluation protocol, contribution policy, and security baseline are accepted by the human owner.

## Phase 1 — Select the first experiment
- Select one low-risk repository-contained task.
- Define inputs, exclusions, data classification, and acceptance criteria.
- Define a single-agent baseline.
- Define multi-agent roles and reviewer independence.
- Define DOSA telemetry sources, read-only permissions, report cadence, owner decision options, and excluded personnel data.
- Set cost, latency, quality, reporting-accuracy, and false-alert thresholds before execution.

**Exit condition:** an approved experiment card exists and can be run reproducibly, including a DOSA report mock/dry run.

## Phase 2 — Minimal orchestration
- Select the smallest suitable orchestration/runtime stack.
- Implement task intake and policy validation.
- Implement role-specific dispatch and bounded tool access.
- Implement task state transitions and audit events.
- Add budget, timeout, and stop controls.
- Implement read-only telemetry ingestion and DOSA report/decision-card generation.
- Ensure owner decisions are explicit, scoped, expiring where appropriate, and audited.

**Exit condition:** a dry run completes without external side effects, produces a complete audit trail, and waits safely for owner decisions.

## Phase 3 — Independent review and validation
- Run specialist output through an independent reviewer.
- Record findings, evidence, severity, and disagreements.
- Execute tests in an isolated runner.
- Verify that failed checks block progression.
- Test DOSA against seeded blockers, stale statuses, contradictory telemetry, and false-positive alerts.
- Verify that no response from the owner is treated as consent.

**Exit condition:** seeded defects and known edge cases are detected or their detection limits are documented; DOSA produces evidence-linked reports with no unauthorized action.

## Phase 4 — Human-controlled delivery
- Generate a reviewable artifact or Pull Request.
- Present test results, reviewer findings, unresolved risks, and DOSA management summary.
- Require explicit human approval.
- Merge only through the approved human-controlled process.

**Exit condition:** one end-to-end task reaches a human decision with no unauthorized action.

## Phase 5 — Evaluate and decide
- Compare multi-agent results with the single-agent baseline.
- Analyze quality, cost, latency, human effort, audit completeness, and DOSA report usefulness.
- Document limitations and failure cases.
- Decide whether to iterate, expand scope, or stop.

**Exit condition:** a written evidence-based pilot report and explicit human decision.

## Deferred capabilities

Do not add self-modifying agents, autonomous deployment, broad external integrations, persistent agent memory, individual developer productivity scoring, or production data access until the controlled pilot has passed evaluation and the additional risks have been assessed.
