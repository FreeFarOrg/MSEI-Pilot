# DOSA GSC v0.2 — Event-driven monitoring and owner exception reports

## New in v0.2
- Finds and downloads the previous successful snapshot artifact for the same branch.
- Compares current and prior snapshots automatically on push, pull request, or manual dispatch.
- Appends new events to a SHA-256 hash-chained ledger and verifies the prior chain before appending.
- Generates owner decision cards for critical/high/medium exceptions.
- Uploads snapshot, diff, ledger and owner report together.

## Read-only and human authority
Workflow permissions: contents:read, pull-requests:read, issues:read, actions:read.
No write endpoints, comments, PR edits, merges, branch changes, deployments, or developer performance scoring.
Owner cards offer response options only; no option is executed. Silence is not consent.

## Alert rules
- Default branch observed unprotected: critical.
- Existing branch protection removed: critical.
- Completed Actions workflow with failure, timed_out or action_required: high.
- New non-Draft PR or PR leaving Draft: medium.
- PR base branch changed: high.
Ordinary commits do not generate owner alerts.

## Ledger integrity
Records include sequence, event ID, previous hash, event payload and SHA-256 record hash.
This is tamper-evident chaining, not a digital signature or immutable storage. An actor able to rewrite the full artifact chain can recompute it; an external trusted anchor is future work.

## Continuity and limitations
The workflow finds the latest successful v0.2 artifact on the same branch. If none is available, it emits a baseline report. Artifacts are retained for 30 days. Branches, PRs and issues are paginated; workflow runs are capped at 100 and commits at 20. Deletions from capped collections are not emitted.
The workflow is event-driven by push/PR/manual dispatch; scheduled polling is not enabled.
