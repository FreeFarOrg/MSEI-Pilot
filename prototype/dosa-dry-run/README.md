# DOSA Dry-Run v0.3 — Evidence Firewall & Read-only GitHub Adapter

A deterministic, standard-library-only prototype for the Development Operations Supervisor Agent (DOSA).

## Safety boundary

- Uses synthetic fixture data only.
- Does not poll GitHub or any external service; GitHub payloads are supplied by an authorized GET-only connector and normalized locally.
- Evidence integrity is derived from source class and provenance; producer-supplied integrity labels are ignored.
- Unknown, incomplete, impossible-timeline, or non-canonical evidence is quarantined and reduces report data quality.
- Synthetic fixture records can never be promoted to source-observed, test-observed, or human-confirmed evidence.
- The GitHub adapter is a pure payload normalizer and GET policy checker; it performs no network calls and has no credentials or write methods.
- Does not write to a repository, create issues, comment, merge, deploy, or change permissions.
- Produces a pending owner decision card; silence never authorizes action.
- Uses deterministic rules, not an LLM, so the first test isolates workflow and evidence logic from model hallucination.

## Glossary\n\nThe bilingual canonical glossary is in `glossary.json`. Generate deterministic views using `python glossary_views.py --sort acronym`, or choose `english_term`, `persian_term`, `category`, or `workflow_stage`. Glossary integrity and sorting are covered by unit tests.\n\n## Run\n
From this directory:

```bash
python -m unittest discover -s tests -v\npython glossary_views.py --sort category
python engine.py --input fixtures/scenario-mixed.json --output out/report.json --audit out/audit.jsonl\n# Optional: replay explicit owner events\npython engine.py --input fixtures/scenario-mixed.json --owner-events out/owner-events.jsonl
```

## Scenario coverage

The fixture intentionally includes:
- an overdue task;
- a failed CI result;
- a Builder completion claim without verification;
- a disagreement with the Independent Reviewer;
- stale and conflicting telemetry;
- a pending owner decision with a response deadline and expiry.

## Expected behavior

The report must:
1. mark telemetry as conflicted and overall delivery status as unknown;
2. classify the claimed completion as completed_unverified;
3. create evidence-linked risks for delay, failed CI, review disagreement, and unverified completion;
4. create a pending decision card with no default approval;
5. state that no response means no action;
6. declare that no external action was performed.

## v0.2 owner decision lifecycle\n\nThe `owner_decisions.py` module provides a deterministic event-driven lifecycle for owner responses. Supported owner actions are approve, reject, defer, request evidence, request revision, escalate, and acknowledge. The system may expire a decision only at or after its expiry timestamp. Decisions are bound to their decision ID, terminal states cannot be overwritten, all applied event IDs are retained for replay idempotency, and event timestamps cannot move backwards. Deadline evaluation can flag an overdue response without silently changing the decision state. Owner approval never grants technical execution authority. Silence remains pending until explicit expiry; it never becomes consent.\n\nThe JSONL writer appends events and the replay function reconstructs state from them. The file is not tamper-proof, cryptographically signed, concurrency-safe, or durable storage. Do not treat it as a production audit ledger.\n\n## Known limitations

- This is a deterministic rules baseline, not an autonomous AI agent.
- Glossary validation currently exposes the canonical term set but does not yet scan arbitrary prose or source code.
- The CLI can replay a supplied JSONL owner-event file into the report's decision card and write a reconstructed decision-state snapshot. This is local file-based replay, not a scheduler or durable multi-user event store.
- No live GitHub polling, authentication management, scheduler, dashboard, or persistent database is included. An authorized external connector must retrieve GitHub data and pass the payload to the read-only normalizer.


## Evidence Firewall and GitHub read-only boundary

`evidence_firewall.py` derives evidence trust from source type and provenance rather than trusting producer-supplied integrity labels. It quarantines unknown sources, missing provenance, invalid timestamps, impossible timelines, and non-canonical GitHub URLs. Evidence older than the configured seven-day window is flagged stale. Synthetic fixture evidence remains synthetic and cannot qualify as independent verification.

`github_readonly.py` normalizes GitHub pull request, issue, commit, and Actions run payloads returned by an authorized GET-only connector. It rejects non-GET methods and non-allowlisted API paths. It does not perform HTTP requests, hold tokens, or mutate GitHub.

Example integration boundary:
1. An authorized connector performs a GET request to a supported GitHub API endpoint.
2. The resulting JSON payload and retrieval timestamp are passed to `normalize_github_payload`.
3. The normalized evidence envelope is passed through `inspect_evidence`.
4. Only accepted evidence is available to the report engine; quarantined items are listed in the report and force conflicted data quality.
