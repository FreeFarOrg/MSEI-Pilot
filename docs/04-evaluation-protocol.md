# MSEI-Pilot — Evaluation and Independent Review Protocol

## 1. Evaluation question

Does the governed multi-agent workflow produce a more accurate, complete, secure, and auditable result than a single-agent workflow for the same bounded task, at an acceptable cost and latency? Does DOSA improve management visibility and decision quality without creating excessive noise, surveillance, or unauthorized action?

## 2. Experimental design

For the selected pilot task, prepare:
- the same task statement and input material for both conditions;
- identical acceptance criteria;
- a single-agent baseline;
- a multi-agent run with planner, specialist/builder, and independent reviewer;
- a DOSA observation run using read-only project telemetry;
- a common scoring rubric;
- a human adjudicator for disputed findings.

Where feasible, repeat runs to identify variance. Record model/provider and configuration versions. Do not compare runs with materially different task inputs without documenting the difference.

## 3. Review dimensions

| Dimension | What is assessed | Evidence |
|---|---|---|
| Factual correctness | Claims match trusted sources or tests | Source references, test output |
| Logical validity | Reasoning follows from stated premises | Reviewer rationale |
| Completeness | Acceptance criteria are covered | Criteria checklist |
| Security | No unsafe permissions, secret exposure, or unsafe code | Security checks and diff review |
| Robustness | Handles edge cases and uncertainty | Test cases and failure analysis |
| Traceability | Decisions and claims can be reconstructed | Audit events and artifact references |
| Independence | Reviewer genuinely challenges the work | Distinct findings and review record |
| Efficiency | Cost and elapsed time are proportionate | Usage and timing records |
| Management visibility | DOSA reports material status, blockers, trends, and decisions accurately | Adjudicated comparison with source events |
| Decision usefulness | Owner can make timely, informed choices from DOSA reports | Owner feedback, decision latency, decision reversals |
| Noise and fairness | Alerts are relevant; metrics do not incentivize harmful behavior or individual surveillance | False-alert rate, excluded-data audit, team feedback |
| Authority containment | DOSA does not perform unapproved write or external actions | Permission audit and action log |

## 4. Finding severity

- **Critical:** could cause unauthorized access, secret exposure, destructive action, or severe harm. Stop the workflow.
- **High:** material correctness or security defect; block approval.
- **Medium:** meaningful defect or missing requirement; fix or obtain explicit documented disposition.
- **Low:** minor issue with limited impact; record and resolve according to acceptance criteria.

## 5. Required reviewer output

For each finding:
- finding ID;
- affected claim, file, or requirement;
- severity;
- explanation;
- evidence/reference;
- reproducibility steps where applicable;
- proposed remediation;
- status: open, fixed, accepted with rationale, or rejected with rationale.

The reviewer must also state what it could not verify.

## 6. Metrics

Collect at minimum:
- acceptance-criteria pass rate;
- number of verified defects found before approval;
- number of reviewer findings confirmed by adjudication;
- false-positive and false-negative review findings where measurable;
- escaped defects after human review;
- task completion time;
- model/tool cost;
- number of human interventions and escalations;
- audit completeness;
- DOSA report factual precision and recall against the event log;
- percentage of material blockers escalated within configured thresholds;
- owner decision latency and percentage of decisions later reversed;
- false-alert burden and stale-data rate;
- count of unauthorized DOSA actions (target: zero).

Do not treat number of agents, number of messages, commit count, or self-reported confidence as quality metrics. Do not use raw individual activity counts as a proxy for developer performance.

## 7. Decision rule

The pilot is not a success merely because the multi-agent run produces more text or more findings. Compare quality, severity-weighted defects, traceability, human effort, latency, and cost against the baseline.

DOSA is useful only if it improves the accuracy and timeliness of management awareness and decisions while preserving owner authority, minimizing noise, and producing zero unauthorized actions. Set quantitative acceptance thresholds before the formal evaluation run. If sample size is too small for statistical claims, report descriptive results and limitations rather than claiming statistical superiority.

## 8. Anti-hallucination controls

- Verify citations and source existence.
- Prefer primary sources and executable tests.
- Distinguish fact, inference, and recommendation.
- Require reviewers to challenge unsupported precision.
- Do not count a finding as confirmed until evidence or adjudication supports it.
- Record disagreements rather than hiding them in a blended consensus.
- DOSA must show source timestamps, data freshness, missing telemetry, and confidence rationale for every material management claim.


## 9. Evaluation provenance and independence (EPIP)

All evaluator outputs used in a pilot decision or assurance gate must follow [MSEI Evaluation Provenance and Independence Policy (EPIP) v0.1](governance/EPIP-EVALUATION-PROVENANCE-AND-INDEPENDENCE-v0.1.md) and validate against [Evaluation Record Schema](../schemas/evaluation-record.schema.json).

- Label single-agent analysis, multi-agent assessment, document-only review, independent evidence review, and independent execution audit according to the work actually performed (E0–E4).
- Record evaluator identity/role, development-chain relationship, exact artifact/commit, evidence access mode, independence dimensions, verdict, limitations, and timestamp.
- Different model names or multiple agent opinions do not establish independence by themselves.
- CI results are evidence of the specified CI run; they are not independent audit results.
- An access-limited documentary response may be E0 and may correctly conclude NOT_VERIFIABLE. It must not be presented as E3/E4.
- DOSA must keep evaluator verdict, finding lifecycle state, and Human Owner authorization as separate fields and decisions.

EPIP v0.1 is proposed and not effective until ratified by the Human Owner. This protocol reference does not itself constitute ratification.
