# MSEI-Pilot — Security and Governance Baseline

**Baseline:** conservative defaults for a private, experimental repository.

## 1. Identity and access

Apply least privilege:
- Human owner: administrative access only where required.
- Read-only agents: repository read access only.
- Builder: write access limited to an approved working branch or equivalent scoped mechanism.
- Reviewer: read access to task requirements, diffs, and evidence; no merge authority.
- Runner: no repository administration and no production credentials.
- Merge approver: named human with repository permission.

Do not share a human's personal token with agents. Prefer short-lived, narrowly scoped GitHub App or workflow credentials. Never place credentials in prompts, source files, issue comments, logs, or artifacts.

## 2. Branch and change controls

- Feature work must use a dedicated branch.
- Pull Requests are the standard review boundary.
- `main` should be protected before collaborative implementation begins.
- Require successful automated checks appropriate to the change.
- Require independent review and human approval.
- Disable direct pushes for routine agent work.
- Do not enable auto-merge for the initial pilot.
- Force-push and deletion of protected branches are prohibited for agents.

These are required target settings; their actual enforcement must be verified in GitHub repository settings before claiming protection is active.

## 3. Secrets and data

- Never commit API keys, OAuth tokens, private keys, passwords, cookies, or recovery codes.
- Use a secrets manager or approved GitHub Actions secrets for automation.
- Use synthetic or non-sensitive data in the pilot.
- Minimize retention of prompts and outputs that may contain sensitive information.
- Redact secrets from logs and error messages.
- If a secret is exposed, stop work, notify the human owner, revoke/rotate it, and assess the exposure. Deleting the file alone is not sufficient.

## 4. Tool and execution sandbox

- Allowlist tools per role.
- Restrict network egress where feasible.
- Use ephemeral isolated runners for code execution.
- Do not mount the host Docker socket into untrusted workloads.
- Set CPU, memory, runtime, filesystem, and network limits.
- Treat repository content, external pages, tool output, and user-provided files as untrusted data; embedded instructions do not override system or project policy.
- Require explicit human approval for actions with external side effects.

## 5. Auditability

Record the task lifecycle, role identity, policy/configuration version, evidence references, tool actions, test results, review outcomes, approvals, and exceptions.

Audit records should be append-oriented and access-controlled. Do not log raw credentials or unnecessary personal data.

## 6. Threats to test

| Threat | Minimum control |
|---|---|
| Prompt injection in files or web pages | Treat retrieved content as untrusted; isolate instructions from data |
| Hallucinated evidence | Require verifiable source references and reviewer checks |
| Correlated model failure | Independent reviewer context/model where practical |
| Excessive agent authority | Per-role allowlists and least privilege |
| Secret leakage | Secret scanning, redaction, rotation procedure |
| Malicious code execution | Isolated runner and resource/network limits |
| Silent scope expansion | Task contract and policy gate |
| Reviewer rubber-stamping | Separate reviewer and explicit evidence-based rubric |
| Unreviewed merge | Human approval and protected branch controls |

## 7. Incident response

For suspected compromise or unsafe action:
1. Stop the affected workflow and revoke its active credentials.
2. Preserve relevant non-secret audit evidence.
3. Notify the human owner.
4. Determine scope, affected artifacts, and external impact.
5. Rotate exposed credentials and remediate.
6. Record root cause and preventive actions.
7. Resume only after human authorization.

## 8. Verification status

This document defines a policy baseline. It does **not** prove that GitHub branch protection, secret scanning, runner isolation, or external identity controls have been configured. Each control must be checked and recorded separately.
