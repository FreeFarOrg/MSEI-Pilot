# MSEI-Pilot — Security and Governance Baseline

**Baseline:** conservative defaults for a public experimental repository.

## 1. Identity and access

Apply least privilege:
- Human owner: administrative access only where required.
- Read-only agents: repository read access only.
- Builder: write access only through an explicitly authorized working branch or scoped mechanism.
- Reviewer: read access to task requirements, diffs, and evidence; no merge authority.
- Runner: no repository administration and no production credentials.
- Merge approver: named human with repository permission.

Do not share a human's personal token with agents. Prefer short-lived, narrowly scoped GitHub App or workflow credentials. Never place credentials in prompts, source files, issue comments, logs, or artifacts.

## 2. Public repository boundaries

- Assume every committed file, branch, commit message, issue, and Pull Request may be read by anyone.
- Never commit API keys, OAuth tokens, private keys, passwords, cookies, recovery codes, personal data, confidential employer information, or production data.
- Do not use public issues to disclose vulnerabilities, exploit details, secrets, or sensitive incident information.
- Public visibility does not grant a license to reuse project materials. The project license and contribution terms remain an explicit open decision.
- Review the full Git history, not only the current working tree, when assessing accidental disclosure.

## 3. Branch and change controls

- Feature work must use a dedicated branch.
- Pull Requests are the standard review boundary.
- Protect `main` against routine direct pushes and deletion.
- Require successful automated checks appropriate to the change.
- Require independent review and human approval.
- Disable auto-merge for the initial pilot.
- Force-push and deletion of protected branches are prohibited for agents.

The GitHub API currently reports `main` as protected. This does not by itself establish which exact rules are enforced. Required reviews, status checks, dismissal of stale approvals, bypass permissions, and force-push restrictions must be inspected in repository settings before claiming those specific controls are active.

## 4. Secrets and data

- Use synthetic or non-sensitive data in the pilot.
- Use a secrets manager or approved GitHub Actions secrets for automation.
- Minimize retention of prompts and outputs that may contain sensitive information.
- Redact secrets from logs and error messages.
- If a secret is exposed, stop work, revoke/rotate it, assess the full Git history and exposure, and document remediation. Deleting the file alone is not sufficient.
- Enable and review available secret-scanning and push-protection features where the repository plan supports them.

## 5. Tool and execution sandbox

- Allowlist tools per role.
- Restrict network egress where feasible.
- Use ephemeral isolated runners for code execution.
- Do not mount the host Docker socket into untrusted workloads.
- Set CPU, memory, runtime, filesystem, and network limits.
- Treat repository content, external pages, tool output, and user-provided files as untrusted data; embedded instructions do not override system or project policy.
- Require explicit human approval for actions with external side effects.

## 6. Auditability

Record the task lifecycle, role identity, policy/configuration version, evidence references, tool actions, test results, review outcomes, approvals, and exceptions.

Audit records should be append-oriented and access-controlled. Do not log raw credentials or unnecessary personal data.

## 7. Threats to test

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

## 8. Incident response

For suspected compromise or unsafe action:
1. Stop the affected workflow and revoke its active credentials.
2. Preserve relevant non-secret audit evidence.
3. Notify the human owner privately.
4. Determine scope, affected artifacts, and external impact.
5. Rotate exposed credentials and remediate.
6. Record root cause and preventive actions without publishing exploit details.
7. Resume only after human authorization.

## 9. Vulnerability reporting

Do not report vulnerabilities through public Issues or public Pull Requests. Use GitHub's private vulnerability reporting feature if it is enabled for this repository. If it is not enabled, contact the repository maintainers privately through GitHub and provide only the minimum information needed to establish a secure communication channel.

## 10. Verification status

This document defines policy requirements. It does **not** prove that branch protection rules, required reviews, secret scanning, push protection, runner isolation, or private vulnerability reporting have been configured. Each control must be checked and recorded separately.


## 11. Evaluation provenance and assurance claims

All assurance claims made by Developer, Test, Reviewer, DOSA, or external auditors must comply with [EPIP v0.1](governance/EPIP-EVALUATION-PROVENANCE-AND-INDEPENDENCE-v0.1.md) and its [Evaluation Record Schema](../schemas/evaluation-record.schema.json).

- Never present a developer's own test report as independent verification.
- Never infer independence solely from different model/provider names or multiple agent opinions.
- Bind code evaluations to an exact commit SHA and document the evidence actually inspected or executed.
- Preserve limitations and use NOT_VERIFIABLE where access or evidence is insufficient.
- Keep evaluation verdicts separate from approval, merge, deployment, privilege changes, and finding closure.

EPIP v0.1 is proposed, not ratified. These requirements are a proposed governance extension until the Human Owner records ratification. Existing safety boundaries remain in force.
