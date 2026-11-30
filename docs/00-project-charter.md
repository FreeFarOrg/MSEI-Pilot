# MSEI-Pilot — Project Charter

**Status:** Draft baseline for controlled pilot  
**Version:** 0.1.1  
**Canonical repository:** `FreeFarOrg/MSEI-Pilot`  
**Repository visibility:** Public  
**Decision authority:** Human project owner

## 1. Purpose

MSEI (Multi-Agent Systems Engineering Initiative) is a governed environment for assigning bounded tasks to multiple AI agents, coordinating their work, independently challenging their outputs, and producing auditable results.

The pilot must test whether a deliberately structured multi-agent workflow improves the quality, traceability, and reliability of a result compared with a single-agent baseline. Multi-agent execution is not assumed to be superior by default.

## 2. Pilot objective

Demonstrate one end-to-end, low-risk workflow:

1. Receive a bounded task and acceptance criteria.
2. Decompose the task into roles and verifiable subtasks.
3. Produce a proposed result with evidence and explicit uncertainty.
4. Obtain an independent critique from a separate reviewer.
5. Resolve or escalate material disagreements.
6. Run defined checks in an isolated environment where applicable.
7. Present a reviewable change or deliverable for human approval.
8. Preserve an audit trail of decisions, evidence, and changes.

## 3. Non-goals for the first pilot

- Unrestricted autonomous agents or self-modifying production systems.
- Autonomous merge, deployment, financial transactions, or external commitments.
- Access to production systems, sensitive personal data, or real credentials.
- Training a new foundation model.
- Building a universal agent marketplace or a general-purpose autonomous organization.
- Assuming that adding more agents automatically improves quality.

## 4. Design principles

- **Human accountability:** consequential decisions remain with an identified human.
- **Least privilege:** each agent receives only the minimum tools and access needed.
- **Separation of duties:** creation, independent review, and approval are distinct roles.
- **Evidence before confidence:** claims must be traceable to sources or tests.
- **Fail closed:** missing permissions, ambiguous scope, or failed checks stop progression.
- **Reproducibility:** inputs, prompts/configuration versions, outputs, and test results are recorded.
- **Provider/model diversity where useful:** independent review should reduce correlated error, not merely add another instance of the same reasoning path.
- **Cost awareness:** quality gains must be measured against latency and cost.
- **Public transparency with controlled changes:** anyone may inspect the public project, while changes to the canonical branch remain subject to review and human approval.

## 5. Success criteria

The pilot is successful only if it demonstrates:

1. A complete trace from task intake to human decision.
2. Clear ownership and bounded permissions for every agent.
3. Independent review that identifies at least seeded or naturally occurring defects, or transparently reports none.
4. Reproducible checks with recorded outcomes.
5. No unauthorized write, merge, deployment, or secret exposure.
6. A measurable comparison against a single-agent baseline.
7. Human-readable explanations for accepted, rejected, and unresolved findings.

Numerical thresholds will be established before the formal evaluation run; they must not be invented retrospectively to make the pilot appear successful.

## 6. Initial use-case selection

The first use case should be a repository-contained engineering/documentation task with:
- low consequence if incorrect;
- clear acceptance criteria;
- publicly approved, non-sensitive inputs;
- objective checks where possible;
- no production credentials or external side effects.

## 7. Decision record

| ID | Decision | Status |
|---|---|---|
| D-001 | Use `FreeFarOrg/MSEI-Pilot` as the sole canonical repository | Accepted |
| D-002 | Make the canonical repository public | Accepted |
| D-003 | Use branch + Pull Request + human approval workflow | Accepted as operating policy |
| D-004 | Start with a controlled pilot, not unrestricted autonomy | Proposed baseline |
| D-005 | Evaluate against a single-agent baseline | Proposed baseline |
| D-006 | No open-source license or contribution license terms have been selected yet | Open; must be resolved before accepting reusable external code contributions |

## 8. Open decisions

- First concrete pilot task and its acceptance tests.
- Orchestration/runtime technology.
- Model/provider allocation for each role.
- Data classification and retention requirements.
- CI/test platform and sandbox implementation.
- Quantitative quality, latency, and cost thresholds.
- Project license and contribution/IP terms.
