# DOSA Decision Registry v0.2

Independent, append-oriented record of owner decisions and their provenance. It is not part of the Owner Console lifecycle and must survive console replacement.

## Boundaries
- GSC integration is read-only: the registry imports evidence references and decision cards from an extracted GSC artifact bundle; it never edits GSC files or invokes GitHub write APIs.
- The registry records an owner's response, not execution. `approve` is not a technical permission and does not trigger an action.
- Missing owner response is not consent. Deferred, escalated, and unresolved decisions remain open until an explicit transition or expiry event.
- Every record carries a sequence, unique event ID, source provenance, previous hash, and record hash.
- Hash chaining is tamper-evident, not immutable storage, a digital signature, or proof of author identity.

## Persistence model
The canonical event stream is `data/events.jsonl`. A record is appended as a new line; existing records must never be edited or deleted by the application. Each append validates the full existing chain before writing. Git commit history provides version history, but repository administrators can still rewrite history.

**Public-repository warning:** this repository is public. Do not write confidential reasons, personal data, private security findings, access tokens, or employer information into the registry. The DGS PR branch contains one non-sensitive Human Owner ratification event for Constitution `MSEI-DOSA-GOV-001 v0.1.0`; it is not a production business decision.

## GSC artifact contract
The read-only adapter expects an extracted Actions artifact directory containing:
- `owner-report.json`
- `event-ledger.json`
- `normalized-snapshot.json`

It validates the repository and snapshot linkage and returns parsed data without changing any source file. The caller must separately record the artifact ID, SHA-256 digest, workflow run ID, and retrieval time in the decision event's provenance.

Current GSC artifacts have 30-day retention. The adapter does not treat an artifact as the durable registry. The registry event stream is the durable record; artifact references are evidence pointers and may eventually expire.

## Run tests
```bash
python -m unittest discover -s prototype/dosa-decision-registry/tests -v
```

## Current non-goals
No web server, owner authentication, digital signature, multi-user concurrency, notifications, automated decision-making, GitHub write integration, or claim of WORM storage. Those require separate security design and approval.


## v0.2 compatibility

The v0.2 event schema is defined in `schemas/decision-event.schema.json`. The API retains `read_registry` and `load_gsc_artifact_bundle` entry points for compatibility with callers using earlier names. JSONL persistence uses one physical line per event and verifies the hash chain before append.
