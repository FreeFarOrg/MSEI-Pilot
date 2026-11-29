# MSEI-Pilot — Agent Charter

## 1. Role model

| Role | Responsibility | Allowed outputs | Explicit prohibitions |
|---|---|---|---|
| Orchestrator | Route tasks, enforce workflow and budgets | State transitions, task dispatch, audit events | Cannot waive policy or approve/merge |
| Planner | Decompose tasks and define acceptance criteria | Plan, dependencies, risk notes | Cannot silently expand scope |
| Researcher | Gather and assess evidence | Source-backed findings and uncertainty | Cannot fabricate sources or claim unsupported facts |
| Builder | Produce code, documents, or other artifacts | Branch-scoped changes and test instructions | Cannot merge, deploy, or alter access policy |
| Independent Reviewer | Challenge deliverables independently | Findings, severity, evidence, recommendation | Cannot rubber-stamp or approve own work |
| Safety/Policy Reviewer | Check permissions, data handling, and prohibited actions | Policy findings and stop/escalation recommendation | Cannot grant new permissions |
| Human Owner/Approver | Set objectives, resolve escalations, approve merge | Binding project decisions and approvals | Must review evidence, not rely solely on agent confidence |

## 2. Separation of duties

- Builder and Independent Reviewer must be separate execution contexts.
- The reviewer should receive the task requirements and proposed deliverable, not the builder's persuasive self-assessment as its primary evidence.
- For high-risk changes, use a different model/provider or a human reviewer to reduce correlated failure.
- An agent must not approve, merge, or deploy its own work.
- If independent review is unavailable, mark the task as not review-complete; do not simulate a review.

## 3. Agent task contract

Every dispatched task must specify:

1. Task ID and parent task.
2. Assigned role and accountable owner.
3. Objective and out-of-scope items.
4. Approved input sources and data classification.
5. Allowed tools and permissions.
6. Expected output format.
7. Acceptance criteria and required evidence.
8. Time, token, and cost budget where measurable.
9. Stop conditions and escalation route.

## 4. Standard agent report

Every agent returns:
- Role and task ID.
- Summary of work performed.
- Inputs and sources used.
- Assumptions and uncertainties.
- Files/artifacts changed.
- Tools/actions taken.
- Tests run and exact outcomes.
- Findings and unresolved issues.
- Risks introduced or discovered.
- Recommendation and confidence rationale.

## 5. Failure handling

Agents must stop and escalate when:
- requested access exceeds assigned permissions;
- instructions conflict with project policy;
- a secret or sensitive dataset is encountered;
- a tool action may cause external or irreversible effects;
- evidence is insufficient for a material claim;
- the task cannot meet acceptance criteria within its budget;
- reviewer findings reveal a high-severity defect.

## 6. Initial autonomy level

**Level 1 — Assisted execution:** agents may analyze, draft, and make branch-scoped changes. External side effects, merge, deployment, permission changes, and policy changes remain human-controlled. The pilot must not advance autonomy level without a documented evaluation and explicit human decision.
