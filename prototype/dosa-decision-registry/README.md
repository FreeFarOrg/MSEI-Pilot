# DOSA Decision Registry v0.2

Independent append-oriented owner decision history, separate from the Owner Console lifecycle.

## Live GSC v0.2 integration
The adapter accepts the exact five-file Actions artifact produced by GSC v0.2:
- `normalized-snapshot.json`
- `event-ledger.json`
- `change-events.json`
- `snapshot.json`
- `owner-report.json`

It verifies the downloaded ZIP SHA-256 against GitHub artifact metadata, rejects unexpected/duplicate/path-traversal ZIP members and oversized files, checks repository and snapshot linkage, and verifies the GSC event-ledger sequence/hash chain and declared head hash. It imports evidence as read-only context; it does not convert GSC change events into owner decisions and does not modify GSC artifacts.

## History and recovery
- Canonical event stream: `data/events.jsonl`.
- Append validates the complete chain and uses an exclusive lock to prevent concurrent writers from silently interleaving.
- `export_history` creates a verified backup and reports its SHA-256.
- `restore_history` verifies the backup before atomically replacing the destination.
- Hash chains detect modification but are not signatures, WORM storage, or proof against an administrator rewriting the complete history. Store backup digests outside this repository.

## Security boundary
This repository is public. Do not commit real owner decisions, private rationale, personal data, credentials, or confidential findings. The registry remains empty in this pilot. The live GSC artifact is used as synthetic/public repository evidence only. No owner decision is inferred from alerts, and no action is executed.

No production authentication, digital signatures, external immutable anchor, encrypted private database, or multi-host locking is claimed. Production use requires private storage, identity verification, authorization, encrypted backups, key management, and an independent security review.

## Tests
```bash
python -m unittest discover -s tests -v
```
