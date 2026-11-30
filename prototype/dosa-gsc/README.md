# DOSA GSC v0.1 — GitHub Snapshot Collector

GSC is a read-only observation component for MSEI/DOSA. It normalizes GitHub repository snapshots and compares two snapshots to produce deterministic, auditable change events.

## Scope in v0.1

Captured collections:
- Repository metadata (full name, default branch, visibility, archived)
- Branches (including GitHub's protected flag)
- Pull requests
- Issues (excluding pull-request records)
- GitHub Actions workflow runs
- Recent commits

The collector separates **observation** from **interpretation**. It does not decide whether a developer performed well, whether a PR should be approved, or whether a change is safe.

## Safety boundary

- GitHub API collection runs in a workflow using the built-in `GITHUB_TOKEN`.
- Workflow permissions are read-only: `contents: read`, `pull-requests: read`, `issues: read`, `actions: read`.
- No PAT, personal credential, write API, merge, comment, issue update, or branch mutation is used.
- The Python collector is pure local processing; it makes no network calls and reads no credentials.
- The workflow is triggered by pushes to the GSC feature branch and pull requests; no scheduled polling is enabled in v0.1.

## Snapshot comparison and false-removal protection

Every collection has an explicit coverage declaration. A resource removal is emitted **only if the current snapshot marks that collection complete**. For capped collections (recent 100 workflow runs, recent 20 commits), removals are suppressed and a coverage warning is emitted. This prevents a truncated page from being misreported as a deleted resource.

Events are deterministic for the same pair of snapshots. Each event has a SHA-256-derived identifier. The snapshot ID excludes capture time, so identical observed content has the same snapshot ID.

## Manual comparison

Download two snapshot artifacts and compare them locally:

```bash
python gsc.py --previous previous/snapshot.json --current current/snapshot.json --output out/change-events.json
```

Normalize and fingerprint a single snapshot:

```bash
python gsc.py --current current/snapshot.json --output out/normalized-snapshot.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Current limitations

- v0.1 captures a snapshot and uploads it as a GitHub Actions artifact; it does not automatically retrieve and compare the prior artifact.
- No durable external event store, tamper-evident signature, or continuous polling.
- No automatic developer scoring or performance ranking.
- Branch protection is observed as GitHub reports it; GSC does not change protection rules.
- The initial workflow captures all branches, all PRs and issues via pagination, plus the latest 100 workflow runs and latest 20 commits. Capped collections are marked incomplete.

## Next gate

Before enabling a schedule or persistent event store, validate one manually collected snapshot against the live repository, then test a second snapshot and confirm that only genuine state changes are emitted.
