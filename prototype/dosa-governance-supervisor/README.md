# DOSA Governance Supervisor — MVP v0.1

**Status:** Experimental, read-only pilot  
**Constitution:** MSEI-DOSA-GOV-001 v0.1.0 (ratified by Human Owner; source commit `3337bb3860c9da400b062377b1fdd8fd5bd05fee`; ratification event `DOSA-CONST-RATIFY-2026-11-30-001` recorded in the PR branch)  
**Runtime:** Python 3.11+; standard library only

## Ratification

The Human Owner explicitly ratified the exact Constitution content identified by source commit `3337bb3860c9da400b062377b1fdd8fd5bd05fee` and content blob `42ab6a0dbe4c9a65f9b6e83fcf18c16192fc2c72`. The corresponding `approve` event is recorded in `prototype/dosa-decision-registry/data/events.jsonl` on this PR branch, with a verified SHA-256 record hash. The event records policy ratification only; it does not authorize PR merge, enable branch protection, grant agent write privileges, or certify production readiness.

## Scope

This prototype demonstrates:
- a deterministic, fail-closed policy evaluator;
- bounded agent identity and task authorization checks;
- separation between evidence, findings, and owner decisions;
- emergency hold state with no agent self-release;
- read-only validation of Decision Registry event streams;
- JSON management reports.

It does **not** connect to GitHub, n8n, production systems, credentials, or live owner authentication. It cannot append to the Decision Registry, modify policies, merge PRs, deploy, or execute owner decisions.

## Run

From the repository root:

```bash
PYTHONPATH=prototype/dosa-governance-supervisor python -m unittest discover -s prototype/dosa-governance-supervisor/tests -v
```

Generate a sample policy decision:

```bash
PYTHONPATH=prototype/dosa-governance-supervisor python -c "from dgs.policy import evaluate; print(evaluate({'action':'registry.read','agent':{'agent_id':'dgs-local','role':'supervisor','active':True,'tools':['registry.read']},'task':{'task_id':'demo','expires_at':'2099-01-01T00:00:00Z'},'evidence_refs':['fixture:demo'],'policy_version':'0.1.0'}))"
```

## Decision semantics

The evaluator returns `ALLOW`, `DENY`, `HOLD`, or `ESCALATE`. Unknown actions, unknown identities, missing provenance, invalid timestamps, and expired tasks fail closed. A policy decision is a technical gate only; it is not owner approval.

## Emergency hold

The prototype models a hold state and only accepts a resume transition when the actor is explicitly identified as `human_owner` and supplies a non-empty decision reference. This is a testable boundary, not authentication. Production resumption requires a separately authenticated owner channel and independent remediation review.

## Decision Registry compatibility

The registry adapter reads JSONL and validates the existing hash chain. It never writes to the registry. Hash chaining is tamper-evident, not a digital signature or immutable external storage.

## Security limitations

- No cryptographic identity verification or live authorization.
- No multi-process/distributed locking.
- No signed policy bundle or external trusted timestamp.
- No GitHub integration or automatic action execution.
- Do not use real or confidential data in this public repository.
