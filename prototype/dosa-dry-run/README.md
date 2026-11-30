# DOSA Dry-Run v0.2 — Owner Decision Lifecycle

A deterministic, standard-library-only prototype for the Development Operations Supervisor Agent (DOSA).

## Safety boundary

- Uses synthetic fixture data only.
- Does not connect to GitHub or any external service.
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
- No live GitHub adapter, authentication, scheduler, dashboard, or persistent database is included.
