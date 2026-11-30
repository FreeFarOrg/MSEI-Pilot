# MSEI-Pilot — Initial Architecture

**Status:** Proposed architecture; implementation technology not yet selected.

## 1. Logical flow

```text
Human / Task Owner <---------------- Executive brief + decision options
       |                                           ^
       v                                           |
Task Intake & Policy Gate                          |
       |                                           |
       v                                           |
Orchestrator -----> Audit/Event Log                |
       |                                           |
       +----> Planner Agent                        |
       +----> Specialist / Builder Agents          |
       +----> Independent Reviewer                 |
       +----> Safety / Policy Reviewer             |
       +----> Isolated Runner                      |
       |                                           |
       +----> Development Operations Supervisor ---+
                    |
                    +--> Activity / PR / CI / milestone monitoring
                    +--> Risk, delay, workload, quality trend analysis
                    +--> Owner decision queue
       |
       v
Reconciliation / Human Approval Gate
       |
       v
Pull Request / Deliverable
       |
       v
Human Merge
```

## 2. Components and responsibilities

### Task Intake & Policy Gate
Validates task scope, objective, data classification, allowed tools, risk level, and acceptance criteria. Rejects or pauses ambiguous or disallowed tasks.

### Orchestrator
Coordinates state transitions, dispatches bounded tasks, enforces time/cost limits, and records events. It is a coordinator, not an authority that can override policy or human approval.

### Planner Agent
Breaks the task into small steps, defines dependencies, and proposes acceptance criteria. It does not approve its own plan for high-impact work.

### Specialist / Builder Agents
Perform bounded research, analysis, documentation, or coding. Each receives only the task context and tools needed for its assignment.

### Independent Reviewer
Challenges the result using a distinct review context and, where practical, a different model/provider. It checks factual support, logic, security, completeness, and compliance with acceptance criteria. It must not merely paraphrase the author.

### Safety / Policy Reviewer
Checks permissions, data handling, policy compliance, and prohibited actions. It can recommend blocking or escalation but cannot grant permissions.

### Development Operations Supervisor Agent (DOSA)
Acts as an independent development-operations observer and management reporting function. It monitors authorized, auditable project signals such as:
- developer and agent task status, ownership, workload, blockers, and handoffs;
- branch and Pull Request activity, review age, unresolved comments, and merge readiness;
- CI/test outcomes, regressions, build failures, and recurring defect patterns;
- milestone progress, schedule variance, scope changes, and dependency risks;
- compliance with task contracts, review separation, approval gates, and repository policy.

DOSA produces:
1. **Operational digest:** what changed, what completed, what is blocked, and what is overdue.
2. **Management summary:** milestone health, delivery confidence with rationale, quality trends, key risks, cost/latency where available, and decisions needed.
3. **Evidence ledger:** links to PRs, commits, issues, CI runs, task events, and the exact observations behind each finding.
4. **Owner decision queue:** prioritized questions with impact, options, recommendation, consequences, and deadline/urgency where grounded.

DOSA is read-only by default. It may prepare draft assignments, comments, plans, or workflow changes only as proposals. It must not independently reassign people, change priorities, modify code, approve/reject/merge PRs, change permissions, contact external parties, or alter budgets. Such actions require explicit, scoped owner authorization and must be executed by the appropriate authorized actor, not by silently expanding DOSA's privileges.

DOSA must distinguish observed facts, inferred risks, forecasts, and recommendations; cite source artifacts; report missing telemetry; avoid equating activity volume with productivity; and disclose uncertainty. It must not score individual developers using opaque or surveillance-like metrics. Use team/process-level indicators and contextualize workload data.

### Reconciliation / Escalation
Classifies findings as accepted, rejected with reasons, or unresolved. Material disagreements and high-severity findings go to the human owner.

### Isolated Runner
Executes approved tests and validation in a restricted environment. It must not receive production secrets or unrestricted host access.

### Audit/Event Log
Stores task ID, actor/role, timestamps, input/output references, model and configuration identifiers where available, tool/action records, approvals, test outcomes, DOSA observations, owner decisions, and exceptions. Secrets and unnecessary personal data must be excluded.

### Human Approval Gate
Presents the proposed change, evidence, reviewer findings, unresolved risks, DOSA management summary, and test results. Only a human with the required repository permission can authorize merge.

## 3. DOSA reporting and owner interaction

DOSA reports on a configurable cadence (for example, daily digest and milestone-triggered alerts) and immediately escalates critical security, policy, or delivery-blocking events. Cadence and thresholds must be configured by the owner; the agent must not invent urgency.

Each management report ends with a compact decision card:
- **Approve:** authorize one precisely scoped action.
- **Reject:** decline the proposal and record the reason.
- **Request revision:** ask for more evidence or a revised proposal.
- **Defer:** postpone until a stated date or event.
- **Investigate:** authorize a bounded fact-finding task.
- **Escalate:** route the matter to a named human authority.
- **No action / acknowledge:** record receipt without changing project state.

No option is preselected. Silence is not consent. If the owner does not respond, DOSA retains the item as pending and follows the configured reminder/escalation policy; it does not execute the proposed action.

Every owner decision must bind to a report ID, proposal ID, scope, expiry/validity window where appropriate, and identity of the approver. Any material scope change requires renewed approval.

## 4. Control plane and execution plane

- **Control plane:** policy checks, task state, role assignment, budgets, approvals, and audit events.
- **Execution plane:** model calls, tools, code execution, tests, and artifact production.
- **Observability plane:** read-only project telemetry, metrics, evidence references, and management reporting.

The execution and observability planes must not be able to modify control-plane policy or elevate their own permissions.

## 5. Required task state machine

```text
RECEIVED
  -> VALIDATED
  -> PLANNED
  -> IN_PROGRESS
  -> REVIEW_PENDING
  -> RECONCILIATION
  -> TEST_PENDING
  -> HUMAN_APPROVAL
  -> APPROVED -> MERGED (human action)

DOSA_REPORT_PENDING -> OWNER_DECISION_PENDING
OWNER_DECISION_PENDING -> APPROVED / REJECTED / REVISION_REQUESTED / DEFERRED / INVESTIGATION_AUTHORIZED / ESCALATED / ACKNOWLEDGED
```

Any stage may transition to `BLOCKED` or `REJECTED`. A failed required check must not transition to approval. A task may return to `IN_PROGRESS` only with a recorded reason and bounded revision scope. DOSA's reporting state machine is advisory and cannot bypass the delivery approval state machine.

## 6. Minimum event schema

Each event should capture:
- `event_id`, `task_id`, `timestamp`
- `actor_id`, `actor_role`
- `event_type`, `status`
- `input_refs`, `output_refs`
- `policy_version`, `prompt_or_config_version`
- `tool_name`, `action_summary` (when applicable)
- `evidence_refs`, `test_results`
- `approval_identity` and `approval_scope` (when applicable)
- `report_id`, `proposal_id`, `owner_decision`, `decision_expiry` (for DOSA interactions)
- `error_or_exception`

Do not store raw secrets, access tokens, or full sensitive payloads in the audit log.

## 7. Technology decisions intentionally deferred

The pilot should not lock in n8n, LangGraph, AutoGen, CrewAI, an agent framework, a model provider, a vector database, or a hosting platform before the use case and constraints are documented. Select the smallest stack that can satisfy the control requirements and run the baseline experiment.
