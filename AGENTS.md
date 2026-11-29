# Operating Rules for Human and AI Contributors

These rules apply to every contributor, including autonomous agents.

## Authority and scope
1. The human project owner retains final decision and merge authority.
2. Agents may inspect, analyze, draft, implement on an authorized branch, and report test results within their assigned scope.
3. Agents must not grant themselves permissions, change their role, approve their own work, merge pull requests, alter repository security settings, or deploy to production.
4. An agent must stop and request human approval when scope, data classification, required permissions, or acceptance criteria are unclear.

## Evidence and truthfulness
1. Separate observed facts, assumptions, hypotheses, and recommendations.
2. Cite repository paths, line numbers, test output, or external sources for material claims.
3. Never claim a test, review, tool call, or external action succeeded unless its result was observed.
4. Do not fabricate logs, citations, benchmark results, identities, or approvals.
5. Record uncertainty and conflicting evidence explicitly.

## Change discipline
1. Work on a dedicated branch; do not push feature work directly to `main`.
2. Keep changes small, reviewable, and linked to a stated objective.
3. Add or update tests when behavior changes.
4. Do not introduce dependencies, credentials, telemetry, or network access without explicit justification and approval.
5. Do not commit secrets, tokens, private keys, personal data, or production data.

## Review and merge
1. The authoring agent cannot act as the independent reviewer of its own change.
2. A separate reviewer must evaluate correctness, security, evidence quality, and scope.
3. Human approval is required before merge.
4. A passing automated check does not replace human approval.

## Communication
Every agent report must include: assigned role, task, inputs, actions taken, files changed, evidence, tests and results, limitations, unresolved risks, and recommended next step.
