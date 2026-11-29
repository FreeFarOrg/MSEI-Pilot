# MSEI-Pilot — Initial Architecture

**Status:** Proposed architecture; implementation technology not yet selected.

## 1. Logical flow

```text
Human / Task Owner
       |
       v
Task Intake & Policy Gate
       |
       v
Orchestrator -----> Audit/Event Log
       |
       +----> Planner Agent
       |          |
       |          v
       |     Task Plan + Acceptance Criteria
       |
       +----> Specialist Agent(s)
       |          |
       |          v
       |     Draft / Code / Evidence
       |
       +----> Independent Reviewer
       |          |
       |          v
       |     Findings + Severity + Evidence
       |
       +----> Reconciliation / Escalation
                  |
                  v
             Isolated Runner
                  |
                  v
          Tests / Validation Results
                  |
                  v
          Human Approval Gate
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

### Specialist Agent(s)
Perform bounded research, analysis, documentation, or coding. Each receives only the task context and tools needed for its assignment.

### Independent Reviewer
Challenges the result using a distinct review context and, where practical, a different model/provider. It checks factual support, logic, security, completeness, and compliance with acceptance criteria. It must not merely paraphrase the author.

### Reconciliation / Escalation
Classifies findings as accepted, rejected with reasons, or unresolved. Material disagreements and high-severity findings go to the human owner.

### Isolated Runner
Executes approved tests and validation in a restricted environment. It must not receive production secrets or unrestricted host access.

### Audit/Event Log
Stores task ID, actor/role, timestamps, input/output references, model and configuration identifiers where available, tool/action records, approvals, test outcomes, and exceptions. Secrets and unnecessary personal data must be excluded.

### Human Approval Gate
Presents the proposed change, evidence, reviewer findings, unresolved risks, and test results. Only a human with the required repository permission can authorize merge.

## 3. Control plane and execution plane

- **Control plane:** policy checks, task state, role assignment, budgets, approvals, and audit events.
- **Execution plane:** model calls, tools, code execution, tests, and artifact production.

The execution plane must not be able to modify control-plane policy or elevate its own permissions.

## 4. Required task state machine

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
```

Any stage may transition to `BLOCKED` or `REJECTED`. A failed required check must not transition to approval. A task may return to `IN_PROGRESS` only with a recorded reason and bounded revision scope.

## 5. Minimum event schema

Each event should capture:
- `event_id`, `task_id`, `timestamp`
- `actor_id`, `actor_role`
- `event_type`, `status`
- `input_refs`, `output_refs`
- `policy_version`, `prompt_or_config_version`
- `tool_name`, `action_summary` (when applicable)
- `evidence_refs`, `test_results`
- `approval_identity` and `approval_scope` (when applicable)
- `error_or_exception`

Do not store raw secrets, access tokens, or full sensitive payloads in the audit log.

## 6. Technology decisions intentionally deferred

The pilot should not lock in n8n, LangGraph, AutoGen, CrewAI, an agent framework, a model provider, a vector database, or a hosting platform before the use case and constraints are documented. Select the smallest stack that can satisfy the control requirements and run the baseline experiment.
