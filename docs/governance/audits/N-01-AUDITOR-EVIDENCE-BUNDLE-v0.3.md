# MSEI N-01 — Auditor Evidence Bundle v0.3

## 0. Status and exact provenance

- Repository: `FreeFarOrg/MSEI-Pilot`
- Branch: `fix/registry-integrity-v0.1.1-pr6`
- Exact source/test commit: `de79b419fd18365f571b0590b9bab9b219390780`
- CI run: [#46724328785](https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46724328785)
- CI job: `142917982840`, conclusion SUCCESS
- Finding: MSEI-N-001 / N-01
- Current finding state: `FIX_IMPLEMENTED_UNVERIFIED`
- PR #6 remains OPEN / DRAFT / UNMERGED. No merge, deploy, closure, N-02 or N-03 authorization.

This document embeds the source and tests required for independent reproduction. It is intended for auditors whose environment cannot fetch GitHub. All file contents below were retrieved from the exact commit above.

## 1. Evidence summary

- The fix rejects all four Registry-reserved keys, even when their value is null.
- The valid append creates Registry metadata, calculates the record hash, writes the JSONL line, then returns the in-memory object.
- N01-T08 therefore tests post-return mutation isolation.
- The baseline differential test uses a vendored copy of the exact pre-fix source, so no Git history or `git show` is required.
- The exact CI run checked out this exact commit and passed 12 tests.
- The schema validation command ran against the non-empty event data file and succeeded.

CI is developer-side evidence only. It does not replace independent execution by the auditor.

## 2. Vulnerability scope

The original dictionary merge allowed at least `registry_version` and `sequence` to be overridden. `previous_hash` was assigned after the merge and `record_hash` computed afterward; do not overstate the original exploitability of all four fields.

The fix rejects `registry_version`, `sequence`, `previous_hash`, and `record_hash` whenever supplied by the caller, including null-valued keys. The differential test demonstrates the baseline/fixed difference specifically for `sequence=999`.

## 3. N01-T08 acceptance boundary

Because `append_event` persists the JSONL record before returning its object, “mutate returned object before persistence” is inconsistent with this synchronous API. The corrected test mutates the returned object after the call completes and verifies persisted bytes, Registry metadata, nested payload values, and hash-chain integrity remain unchanged.

This is not a claim against direct filesystem tampering, concurrent writers, privileged storage access, or Git history rewriting.

## 4. Independent reproduction instructions

Preserve the relative paths represented in sections 6–10 under `prototype/dosa-decision-registry/`, then run:

```bash
cd prototype/dosa-decision-registry
python -m unittest discover -s tests -v
python -m pip install jsonschema==4.23.0
python - <<'PY'
import json
from pathlib import Path
from jsonschema import validate
schema=json.loads(Path("schemas/decision-event.schema.json").read_text())
for line in Path("data/events.jsonl").read_text().splitlines():
    if line.strip():
        validate(json.loads(line), schema)
print("Schema validation passed")
PY
```

Expected unit test result: `Ran 12 tests`, `OK`. The vendored fixture is imported from `tests/fixtures/registry_pre_fix.py`.

## 5. CI execution evidence

- Run: https://github.com/FreeFarOrg/MSEI-Pilot/actions/runs/46724328785
- Exact checked-out SHA: `de79b419fd18365f571b0590b9bab9b219390780`
- Job ID: `142917982840`
- Runner: Ubuntu 26.04.1
- Python: CPython 3.12.16
- Command: `python -m unittest discover -s tests -v`
- Result: 12 tests passed, including baseline differential, N01-T08, all four non-null injection cases, all four null injection cases, and Registry metadata generation.
- Schema step installed `jsonschema==4.23.0`. The repository data file contains one event. The workflow loop invoked `jsonschema.validate` on that event and the step succeeded.

Selected raw log lines:

```text
2026-12-01T19:16:04.4426893Z Image: ubuntu-26.04
2026-12-01T19:16:06.2012283Z [command]/usr/bin/git rev-parse refs/remotes/origin/fix/registry-integrity-v0.1.1-pr6
2026-12-01T19:16:06.2031868Z de79b419fd18365f571b0590b9bab9b219390780
2026-12-01T19:16:06.2246131Z de79b419fd18365f571b0590b9bab9b219390780
2026-12-01T19:16:06.3355572Z Successfully set up CPython (3.12.16)
2026-12-01T19:16:06.4815047Z test_n01_red_green_against_pre_fix_implementation (test_registry.RegistryTests.test_n01_red_green_against_pre_fix_implementation) ... ok
2026-12-01T19:16:06.4818470Z test_n01_t08_post_append_returned_object_mutation_isolation (test_registry.RegistryTests.test_n01_t08_post_append_returned_object_mutation_isolation) ... ok
2026-12-01T19:16:06.4822627Z test_null_system_managed_fields_cannot_be_injected (test_registry.RegistryTests.test_null_system_managed_fields_cannot_be_injected) ... ok
2026-12-01T19:16:06.4826032Z test_system_managed_fields_cannot_be_injected (test_registry.RegistryTests.test_system_managed_fields_cannot_be_injected) ... ok
2026-12-01T19:16:06.4834791Z test_valid_event_metadata_is_generated_by_registry (test_registry.RegistryTests.test_valid_event_metadata_is_generated_by_registry) ... ok
2026-12-01T19:16:06.4836577Z Ran 12 tests in 0.007s
2026-12-01T19:16:06.4836880Z OK
2026-12-01T19:16:06.4934279Z [36;1m        validate(json.loads(line), schema)[0m
```

## 6. Complete Registry source — `registry.py`

```python
"""DOSA Decision Registry v0.2: append-only events and verified GSC evidence ingestion."""
from __future__ import annotations
import hashlib, json, zipfile
from pathlib import Path, PurePosixPath
from typing import Any

GENESIS_HASH = "0" * 64
ACTIONS = {"approve","reject","request_revision","request_evidence","defer","investigate","escalate","acknowledge","expire","supersede"}
GSC_REQUIRED = {"owner-report.json","event-ledger.json","change-events.json","normalized-snapshot.json","snapshot.json"}

def canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()

def record_hash(record: dict[str, Any]) -> str:
    return digest({k:v for k,v in record.items() if k != "record_hash"})

def verify_chain(records: list[dict[str, Any]]) -> dict[str, Any]:
    previous, seen = GENESIS_HASH, set()
    for seq, row in enumerate(records, 1):
        if row.get("sequence") != seq: raise ValueError(f"Invalid sequence at record {seq}.")
        eid = row.get("event_id")
        if not isinstance(eid, str) or not eid.strip() or eid in seen:
            raise ValueError(f"Missing or duplicate event_id at record {seq}.")
        if row.get("previous_hash") != previous: raise ValueError(f"Broken previous_hash at record {seq}.")
        actual = record_hash(row)
        if row.get("record_hash") != actual: raise ValueError(f"record_hash mismatch at record {seq}.")
        seen.add(eid); previous = actual
    return {"valid":True,"record_count":len(records),"head_hash":previous}

def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    target=Path(path)
    if not target.exists(): return []
    rows=[]
    for n,line in enumerate(target.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        try: value=json.loads(line)
        except json.JSONDecodeError as exc: raise ValueError(f"Invalid JSON at line {n}.") from exc
        if not isinstance(value,dict): raise ValueError(f"Line {n} must be an object.")
        rows.append(value)
    return rows

def append_jsonl(path: str | Path, row: dict[str, Any], id_field: str) -> dict[str, Any]:
    target=Path(path); rows=read_jsonl(target)
    if any(x.get(id_field)==row.get(id_field) for x in rows): raise ValueError(f"Duplicate {id_field}.")
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("a",encoding="utf-8") as out: out.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+"\n")
    return row

RESERVED_EVENT_FIELDS = frozenset({"registry_version", "sequence", "previous_hash", "record_hash"})


def append_event(path: str | Path, event: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(event, dict):
        raise ValueError("Event payload must be an object.")
    injected = RESERVED_EVENT_FIELDS.intersection(event)
    if injected:
        names = ", ".join(sorted(injected))
        raise ValueError(f"Reserved system-managed event field(s): {names}.")
    action = event.get("action")
    if not isinstance(action, str) or action not in ACTIONS: raise ValueError("Unsupported registry action.")
    required=("event_id","decision_id","report_id","proposal_id","source","actor","occurred_at","scope")
    if any(not event.get(k) for k in required): raise ValueError("Missing required event fields.")
    if not isinstance(event.get("event_id"), str) or not isinstance(event.get("decision_id"), str):
        raise ValueError("Invalid event or decision identifier.")
    if not isinstance(event.get("source"), dict) or not isinstance(event.get("actor"), dict) or not isinstance(event.get("scope"), (dict, str)):
        raise ValueError("Invalid source, actor, or scope structure.")
    target=Path(path); rows=read_jsonl(target); verify_chain(rows)
    if any(x["event_id"]==event["event_id"] for x in rows): raise ValueError("Duplicate event_id.")
    row={"registry_version":"0.2.0","sequence":len(rows)+1,**event,"previous_hash":rows[-1]["record_hash"] if rows else GENESIS_HASH}
    row["record_hash"]=record_hash(row)
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("a",encoding="utf-8") as out: out.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+"\n")
    return row

def verify_gsc_ledger(ledger: dict[str,Any]) -> dict[str,Any]:
    if ledger.get("schema_version") != "0.2.0": raise ValueError("Unsupported GSC event-ledger schema.")
    rows=ledger.get("records")
    if not isinstance(rows,list): raise ValueError("GSC ledger records must be an array.")
    previous=GENESIS_HASH
    for seq,row in enumerate(rows,1):
        if row.get("sequence") != seq: raise ValueError(f"GSC ledger sequence error at {seq}.")
        if row.get("previous_hash") != previous: raise ValueError(f"GSC ledger chain break at {seq}.")
        actual=record_hash(row)
        if row.get("record_hash") != actual: raise ValueError(f"GSC ledger hash mismatch at {seq}.")
        previous=actual
    if ledger.get("head_hash") != previous: raise ValueError("GSC ledger head_hash mismatch.")
    return {"valid":True,"record_count":len(rows),"head_hash":previous}

def inspect_gsc_bundle(directory: str | Path, expected_repository: str) -> dict[str,Any]:
    root=Path(directory)
    missing=GSC_REQUIRED-{p.name for p in root.iterdir() if p.is_file()}
    if missing: raise FileNotFoundError("Missing GSC artifact files: "+", ".join(sorted(missing)))
    def load(name):
        value=json.loads((root/name).read_text(encoding="utf-8"))
        if not isinstance(value,dict): raise ValueError(f"{name} must contain a JSON object.")
        return value
    report,ledger,changes,normalized,snapshot=[load(n) for n in ("owner-report.json","event-ledger.json","change-events.json","normalized-snapshot.json","snapshot.json")]
    for item in (report,ledger,changes):
        if item.get("repository") != expected_repository: raise ValueError("GSC artifact repository mismatch.")
    if normalized.get("repository",{}).get("full_name") != expected_repository or snapshot.get("repository",{}).get("full_name") != expected_repository:
        raise ValueError("GSC snapshot repository mismatch.")
    sid=normalized.get("snapshot_id")
    if not sid or report.get("snapshot_id") != sid or changes.get("current_snapshot_id") != sid:
        raise ValueError("GSC snapshot linkage mismatch.")
    if normalized.get("branches") != snapshot.get("branches") or normalized.get("pull_requests") != snapshot.get("pull_requests"):
        raise ValueError("Normalized and raw snapshot collections differ.")
    ledger_check=verify_gsc_ledger(ledger)
    ledger_ids={r.get("event_id") for r in ledger["records"]}
    change_rows=changes.get("events")
    if not isinstance(change_rows,list): raise ValueError("GSC change-events events must be an array.")
    if changes.get("event_count") != len(change_rows): raise ValueError("GSC change event_count mismatch.")
    if any(e.get("event_id") not in ledger_ids for e in change_rows): raise ValueError("Change event is absent from the verified GSC ledger.")
    return {"read_only":True,"repository":expected_repository,"snapshot_id":sid,"schema_version":"0.2.0",
            "owner_report":report,"event_ledger":ledger,"change_events":changes,
            "normalized_snapshot":normalized,"snapshot":snapshot,"ledger_verification":ledger_check}

def verify_artifact_zip(zip_path: str | Path, expected_sha256: str, expected_repository: str) -> dict[str,Any]:
    archive=Path(zip_path)
    actual="sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected_sha256: raise ValueError("Downloaded GSC artifact digest does not match GitHub metadata.")
    with zipfile.ZipFile(archive) as zf:
        names=zf.namelist()
        for name in names:
            p=PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts: raise ValueError("Unsafe path in artifact ZIP.")
        if not GSC_REQUIRED.issubset({PurePosixPath(n).name for n in names}): raise ValueError("Artifact ZIP is missing required GSC files.")
        extract=archive.parent/(archive.stem+"-verified")
        extract.mkdir(exist_ok=True)
        for name in names:
            base=PurePosixPath(name).name
            if base in GSC_REQUIRED: (extract/base).write_bytes(zf.read(name))
    result=inspect_gsc_bundle(extract,expected_repository)
    result["artifact_sha256"]=actual
    return result

def backup_registry(source: str | Path, destination: str | Path) -> dict[str,Any]:
    rows=read_jsonl(source); check=verify_chain(rows)
    payload={"backup_version":"1.0","record_count":len(rows),"head_hash":check["head_hash"],"events":rows}
    Path(destination).parent.mkdir(parents=True,exist_ok=True)
    Path(destination).write_text(json.dumps(payload,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    payload["backup_sha256"]=hashlib.sha256(canonical(payload)).hexdigest()
    return payload

def restore_registry(backup_path: str | Path, destination: str | Path) -> dict[str,Any]:
    payload=json.loads(Path(backup_path).read_text(encoding="utf-8"))
    rows=payload.get("events")
    if payload.get("backup_version")!="1.0" or not isinstance(rows,list): raise ValueError("Unsupported or malformed registry backup.")
    check=verify_chain(rows)
    if payload.get("record_count")!=len(rows) or payload.get("head_hash")!=check["head_hash"]: raise ValueError("Backup metadata does not match event stream.")
    target=Path(destination); target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists() and target.stat().st_size: raise FileExistsError("Restore destination must be absent or empty.")
    target.write_text("".join(json.dumps(r,sort_keys=True,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    verify_chain(read_jsonl(target))
    return {"restored":True,"record_count":len(rows),"head_hash":check["head_hash"]}


def read_registry(path: str | Path) -> list[dict[str, Any]]:
    """Read the canonical event stream and verify its complete hash chain."""
    rows = read_jsonl(path)
    verify_chain(rows)
    return rows


def load_gsc_artifact_bundle(directory: str | Path, expected_repository: str) -> dict[str, Any]:
    """Compatibility entry point retained for callers using the earlier adapter name."""
    return inspect_gsc_bundle(directory, expected_repository)

```

## 7. Complete test source — `tests/test_registry.py`

```python
import json
import tempfile
import unittest
from pathlib import Path

from registry import append_event, load_gsc_artifact_bundle, read_registry, verify_chain


REPOSITORY = "FreeFarOrg/MSEI-Pilot"
GENESIS_HASH = "0" * 64


def sample_event(event_id="evt-1"):
    return {
        "event_id": event_id,
        "decision_id": "DOSA-DEC-20261130-0001",
        "report_id": "DOSA-RPT-20261130-0001",
        "proposal_id": "PROP-001",
        "source": {"repository": REPOSITORY, "ref": "fixture:synthetic"},
        "actor": {"actor_id": "owner-placeholder", "role": "owner"},
        "action": "acknowledge",
        "occurred_at": "2026-11-30T15:00:00Z",
        "reason": "Synthetic test event only",
        "scope": {"resource": "fixture", "effect": "acknowledgement-only"},
        "valid_until": None,
        "supersedes_event_id": None,
    }


def write_gsc_bundle(root: Path, repository=REPOSITORY):
    files = {
        "owner-report.json": {"repository": repository, "snapshot_id": "s1"},
        "event-ledger.json": {
            "repository": repository, "schema_version": "0.2.0",
            "records": [], "head_hash": GENESIS_HASH
        },
        "change-events.json": {
            "repository": repository, "current_snapshot_id": "s1",
            "event_count": 0, "events": []
        },
        "normalized-snapshot.json": {
            "repository": {"full_name": repository}, "snapshot_id": "s1",
            "branches": [], "pull_requests": []
        },
        "snapshot.json": {
            "repository": {"full_name": repository},
            "branches": [], "pull_requests": []
        },
    }
    for name, value in files.items():
        (root / name).write_text(json.dumps(value), encoding="utf-8")


class RegistryTests(unittest.TestCase):
    def test_append_and_verify_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            first = append_event(path, sample_event())
            second = append_event(path, sample_event("evt-2"))
            records = read_registry(path)
            self.assertEqual([1, 2], [r["sequence"] for r in records])
            self.assertEqual(first["record_hash"], second["previous_hash"])
            self.assertTrue(verify_chain(records)["valid"])
            self.assertEqual(2, len(path.read_text(encoding="utf-8").splitlines()))

    def test_system_managed_fields_cannot_be_injected(self):
        reserved = {
            "registry_version": "99.99.99",
            "sequence": 999,
            "previous_hash": "f" * 64,
            "record_hash": "e" * 64,
        }
        for field, value in reserved.items():
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "events.jsonl"
                    event = sample_event()
                    event[field] = value
                    with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                        append_event(path, event)
                    self.assertFalse(path.exists())

    def test_null_system_managed_fields_cannot_be_injected(self):
        for field in ("registry_version", "sequence", "previous_hash", "record_hash"):
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "events.jsonl"
                    event = sample_event()
                    event[field] = None
                    with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                        append_event(path, event)
                    self.assertFalse(path.exists())

    def test_valid_event_metadata_is_generated_by_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            row = append_event(path, sample_event())
            self.assertEqual("0.2.0", row["registry_version"])
            self.assertEqual(1, row["sequence"])
            self.assertEqual(GENESIS_HASH, row["previous_hash"])
            self.assertEqual(row["record_hash"], json.loads(path.read_text(encoding="utf-8"))["record_hash"])

    def test_n01_red_green_against_pre_fix_implementation(self):
        import importlib.util

        # The baseline source is vendored as a test fixture so this differential
        # test remains reproducible from a source archive without .git history.
        fixture_path = Path(__file__).parent / "fixtures" / "registry_pre_fix.py"
        spec = importlib.util.spec_from_file_location("baseline_registry", fixture_path)
        baseline = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(baseline)

        with tempfile.TemporaryDirectory() as tmp:
            vulnerable_path = Path(tmp) / "baseline-events.jsonl"
            injected = sample_event("baseline-injected")
            injected["sequence"] = 999
            baseline.append_event(vulnerable_path, injected)
            baseline_row = json.loads(vulnerable_path.read_text(encoding="utf-8"))
            self.assertEqual(999, baseline_row["sequence"])

            fixed_path = Path(tmp) / "fixed-events.jsonl"
            fixed_event = sample_event("fixed-injected")
            fixed_event["sequence"] = 999
            with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                append_event(fixed_path, fixed_event)
            self.assertFalse(fixed_path.exists())

    def test_n01_t08_post_append_returned_object_mutation_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            returned = append_event(path, sample_event())
            persisted_before = path.read_bytes()
            original_hash = returned["record_hash"]

            # append_event persists the JSONL record before returning this object.
            # N01-T08 therefore tests caller mutation after append has completed.
            returned["sequence"] = 999
            returned["registry_version"] = "99.99.99"
            returned["previous_hash"] = "f" * 64
            returned["record_hash"] = "e" * 64
            returned["reason"] = "mutated after append"
            returned["source"]["ref"] = "mutated-after-append"
            returned["actor"]["role"] = "forged-after-append"
            returned["scope"]["effect"] = "mutated-after-append"

            self.assertEqual(persisted_before, path.read_bytes())
            persisted = read_registry(path)
            self.assertEqual(1, persisted[0]["sequence"])
            self.assertEqual("0.2.0", persisted[0]["registry_version"])
            self.assertEqual(GENESIS_HASH, persisted[0]["previous_hash"])
            self.assertEqual(original_hash, persisted[0]["record_hash"])
            self.assertEqual("fixture:synthetic", persisted[0]["source"]["ref"])
            self.assertEqual("owner", persisted[0]["actor"]["role"])
            self.assertEqual("acknowledgement-only", persisted[0]["scope"]["effect"])
            self.assertTrue(verify_chain(persisted)["valid"])

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            row = json.loads(path.read_text(encoding="utf-8").strip())
            row["reason"] = "altered"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record_hash mismatch"):
                read_registry(path)

    def test_duplicate_event_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            with self.assertRaisesRegex(ValueError, "Duplicate event_id"):
                append_event(path, sample_event())

    def test_malformed_action_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            event = sample_event()
            event["action"] = ["approve"]
            with self.assertRaisesRegex(ValueError, "Unsupported registry action"):
                append_event(path, event)

    def test_empty_registry_is_valid_empty_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            self.assertEqual([], read_registry(path))

    def test_gsc_import_is_read_only_and_checks_linkage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_gsc_bundle(root)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            result = load_gsc_artifact_bundle(root, REPOSITORY)
            after = {p.name: p.read_bytes() for p in root.iterdir()}
            self.assertTrue(result["read_only"])
            self.assertEqual("s1", result["snapshot_id"])
            self.assertEqual(before, after)

    def test_gsc_import_rejects_mismatched_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_gsc_bundle(root, "someone/else")
            with self.assertRaisesRegex(ValueError, "repository mismatch"):
                load_gsc_artifact_bundle(root, REPOSITORY)


if __name__ == "__main__":
    unittest.main()

```

## 8. Vendored pre-fix baseline — `tests/fixtures/registry_pre_fix.py`

```python
"""DOSA Decision Registry v0.2: append-only events and verified GSC evidence ingestion."""
from __future__ import annotations
import hashlib, json, zipfile
from pathlib import Path, PurePosixPath
from typing import Any

GENESIS_HASH = "0" * 64
ACTIONS = {"approve","reject","request_revision","request_evidence","defer","investigate","escalate","acknowledge","expire","supersede"}
GSC_REQUIRED = {"owner-report.json","event-ledger.json","change-events.json","normalized-snapshot.json","snapshot.json"}

def canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()

def record_hash(record: dict[str, Any]) -> str:
    return digest({k:v for k,v in record.items() if k != "record_hash"})

def verify_chain(records: list[dict[str, Any]]) -> dict[str, Any]:
    previous, seen = GENESIS_HASH, set()
    for seq, row in enumerate(records, 1):
        if row.get("sequence") != seq: raise ValueError(f"Invalid sequence at record {seq}.")
        eid = row.get("event_id")
        if not isinstance(eid, str) or not eid.strip() or eid in seen:
            raise ValueError(f"Missing or duplicate event_id at record {seq}.")
        if row.get("previous_hash") != previous: raise ValueError(f"Broken previous_hash at record {seq}.")
        actual = record_hash(row)
        if row.get("record_hash") != actual: raise ValueError(f"record_hash mismatch at record {seq}.")
        seen.add(eid); previous = actual
    return {"valid":True,"record_count":len(records),"head_hash":previous}

def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    target=Path(path)
    if not target.exists(): return []
    rows=[]
    for n,line in enumerate(target.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        try: value=json.loads(line)
        except json.JSONDecodeError as exc: raise ValueError(f"Invalid JSON at line {n}.") from exc
        if not isinstance(value,dict): raise ValueError(f"Line {n} must be an object.")
        rows.append(value)
    return rows

def append_jsonl(path: str | Path, row: dict[str, Any], id_field: str) -> dict[str, Any]:
    target=Path(path); rows=read_jsonl(target)
    if any(x.get(id_field)==row.get(id_field) for x in rows): raise ValueError(f"Duplicate {id_field}.")
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("a",encoding="utf-8") as out: out.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+"\n")
    return row

def append_event(path: str | Path, event: dict[str, Any]) -> dict[str, Any]:
    action = event.get("action")
    if not isinstance(action, str) or action not in ACTIONS: raise ValueError("Unsupported registry action.")
    required=("event_id","decision_id","report_id","proposal_id","source","actor","occurred_at","scope")
    if any(not event.get(k) for k in required): raise ValueError("Missing required event fields.")
    if not isinstance(event.get("event_id"), str) or not isinstance(event.get("decision_id"), str):
        raise ValueError("Invalid event or decision identifier.")
    if not isinstance(event.get("source"), dict) or not isinstance(event.get("actor"), dict) or not isinstance(event.get("scope"), (dict, str)):
        raise ValueError("Invalid source, actor, or scope structure.")
    target=Path(path); rows=read_jsonl(target); verify_chain(rows)
    if any(x["event_id"]==event["event_id"] for x in rows): raise ValueError("Duplicate event_id.")
    row={"registry_version":"0.2.0","sequence":len(rows)+1,**event,"previous_hash":rows[-1]["record_hash"] if rows else GENESIS_HASH}
    row["record_hash"]=record_hash(row)
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("a",encoding="utf-8") as out: out.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+"\n")
    return row

def verify_gsc_ledger(ledger: dict[str,Any]) -> dict[str,Any]:
    if ledger.get("schema_version") != "0.2.0": raise ValueError("Unsupported GSC event-ledger schema.")
    rows=ledger.get("records")
    if not isinstance(rows,list): raise ValueError("GSC ledger records must be an array.")
    previous=GENESIS_HASH
    for seq,row in enumerate(rows,1):
        if row.get("sequence") != seq: raise ValueError(f"GSC ledger sequence error at {seq}.")
        if row.get("previous_hash") != previous: raise ValueError(f"GSC ledger chain break at {seq}.")
        actual=record_hash(row)
        if row.get("record_hash") != actual: raise ValueError(f"GSC ledger hash mismatch at {seq}.")
        previous=actual
    if ledger.get("head_hash") != previous: raise ValueError("GSC ledger head_hash mismatch.")
    return {"valid":True,"record_count":len(rows),"head_hash":previous}

def inspect_gsc_bundle(directory: str | Path, expected_repository: str) -> dict[str,Any]:
    root=Path(directory)
    missing=GSC_REQUIRED-{p.name for p in root.iterdir() if p.is_file()}
    if missing: raise FileNotFoundError("Missing GSC artifact files: "+", ".join(sorted(missing)))
    def load(name):
        value=json.loads((root/name).read_text(encoding="utf-8"))
        if not isinstance(value,dict): raise ValueError(f"{name} must contain a JSON object.")
        return value
    report,ledger,changes,normalized,snapshot=[load(n) for n in ("owner-report.json","event-ledger.json","change-events.json","normalized-snapshot.json","snapshot.json")]
    for item in (report,ledger,changes):
        if item.get("repository") != expected_repository: raise ValueError("GSC artifact repository mismatch.")
    if normalized.get("repository",{}).get("full_name") != expected_repository or snapshot.get("repository",{}).get("full_name") != expected_repository:
        raise ValueError("GSC snapshot repository mismatch.")
    sid=normalized.get("snapshot_id")
    if not sid or report.get("snapshot_id") != sid or changes.get("current_snapshot_id") != sid:
        raise ValueError("GSC snapshot linkage mismatch.")
    if normalized.get("branches") != snapshot.get("branches") or normalized.get("pull_requests") != snapshot.get("pull_requests"):
        raise ValueError("Normalized and raw snapshot collections differ.")
    ledger_check=verify_gsc_ledger(ledger)
    ledger_ids={r.get("event_id") for r in ledger["records"]}
    change_rows=changes.get("events")
    if not isinstance(change_rows,list): raise ValueError("GSC change-events events must be an array.")
    if changes.get("event_count") != len(change_rows): raise ValueError("GSC change event_count mismatch.")
    if any(e.get("event_id") not in ledger_ids for e in change_rows): raise ValueError("Change event is absent from the verified GSC ledger.")
    return {"read_only":True,"repository":expected_repository,"snapshot_id":sid,"schema_version":"0.2.0",
            "owner_report":report,"event_ledger":ledger,"change_events":changes,
            "normalized_snapshot":normalized,"snapshot":snapshot,"ledger_verification":ledger_check}

def verify_artifact_zip(zip_path: str | Path, expected_sha256: str, expected_repository: str) -> dict[str,Any]:
    archive=Path(zip_path)
    actual="sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected_sha256: raise ValueError("Downloaded GSC artifact digest does not match GitHub metadata.")
    with zipfile.ZipFile(archive) as zf:
        names=zf.namelist()
        for name in names:
            p=PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts: raise ValueError("Unsafe path in artifact ZIP.")
        if not GSC_REQUIRED.issubset({PurePosixPath(n).name for n in names}): raise ValueError("Artifact ZIP is missing required GSC files.")
        extract=archive.parent/(archive.stem+"-verified")
        extract.mkdir(exist_ok=True)
        for name in names:
            base=PurePosixPath(name).name
            if base in GSC_REQUIRED: (extract/base).write_bytes(zf.read(name))
    result=inspect_gsc_bundle(extract,expected_repository)
    result["artifact_sha256"]=actual
    return result

def backup_registry(source: str | Path, destination: str | Path) -> dict[str,Any]:
    rows=read_jsonl(source); check=verify_chain(rows)
    payload={"backup_version":"1.0","record_count":len(rows),"head_hash":check["head_hash"],"events":rows}
    Path(destination).parent.mkdir(parents=True,exist_ok=True)
    Path(destination).write_text(json.dumps(payload,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    payload["backup_sha256"]=hashlib.sha256(canonical(payload)).hexdigest()
    return payload

def restore_registry(backup_path: str | Path, destination: str | Path) -> dict[str,Any]:
    payload=json.loads(Path(backup_path).read_text(encoding="utf-8"))
    rows=payload.get("events")
    if payload.get("backup_version")!="1.0" or not isinstance(rows,list): raise ValueError("Unsupported or malformed registry backup.")
    check=verify_chain(rows)
    if payload.get("record_count")!=len(rows) or payload.get("head_hash")!=check["head_hash"]: raise ValueError("Backup metadata does not match event stream.")
    target=Path(destination); target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists() and target.stat().st_size: raise FileExistsError("Restore destination must be absent or empty.")
    target.write_text("".join(json.dumps(r,sort_keys=True,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    verify_chain(read_jsonl(target))
    return {"restored":True,"record_count":len(rows),"head_hash":check["head_hash"]}


def read_registry(path: str | Path) -> list[dict[str, Any]]:
    """Read the canonical event stream and verify its complete hash chain."""
    rows = read_jsonl(path)
    verify_chain(rows)
    return rows


def load_gsc_artifact_bundle(directory: str | Path, expected_repository: str) -> dict[str, Any]:
    """Compatibility entry point retained for callers using the earlier adapter name."""
    return inspect_gsc_bundle(directory, expected_repository)

```

## 9. Baseline fixture provenance

```text
# N-01 differential-test baseline fixture provenance

- Source repository: `FreeFarOrg/MSEI-Pilot`
- Original source path: `prototype/dosa-decision-registry/registry.py`
- Original source commit: `a7f935a9e6135ae77483c85e2e53e23448b87789`
- Original Git blob SHA: `ee848f405b702b08bbcb99c1cdf72bf8f49b44f7`
- Vendored fixture path: `tests/fixtures/registry_pre_fix.py`
- Fixture is a byte-for-byte copy of the original source file at the stated commit. The test suite loads this fixture directly; it no longer requires a Git repository or historical object database.
- Differential assertion remains scoped to the demonstrated `sequence=999` injection: baseline persists the injected value; fixed implementation rejects it. This does not claim that all four reserved keys were exploitable in the baseline.

```

## 10. JSON Schema — `schemas/decision-event.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://msei.example/schemas/dosa-decision-registry-event-0.2.0.json",
  "title": "DOSA Decision Registry Event v0.2.0",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "registry_version",
    "sequence",
    "event_id",
    "decision_id",
    "report_id",
    "proposal_id",
    "source",
    "actor",
    "action",
    "occurred_at",
    "scope",
    "previous_hash",
    "record_hash"
  ],
  "properties": {
    "registry_version": {
      "const": "0.2.0"
    },
    "sequence": {
      "type": "integer",
      "minimum": 1
    },
    "event_id": {
      "type": "string",
      "minLength": 1
    },
    "decision_id": {
      "type": "string",
      "minLength": 1
    },
    "report_id": {
      "type": "string",
      "minLength": 1
    },
    "proposal_id": {
      "type": "string",
      "minLength": 1
    },
    "source": {
      "type": "object",
      "required": [
        "repository",
        "ref"
      ],
      "properties": {
        "repository": {
          "type": "string",
          "minLength": 1
        },
        "ref": {
          "type": "string",
          "minLength": 1
        },
        "path": {
          "type": "string",
          "minLength": 1
        },
        "content_blob_sha": {
          "type": "string",
          "pattern": "^[a-f0-9]{40,64}$"
        },
        "workflow_run_id": {
          "type": "integer",
          "minimum": 1
        },
        "artifact_id": {
          "type": "integer",
          "minimum": 1
        },
        "artifact_digest": {
          "type": "string",
          "pattern": "^sha256:[a-f0-9]{64}$"
        },
        "snapshot_id": {
          "type": "string",
          "minLength": 1
        },
        "alert_id": {
          "type": "string",
          "minLength": 1
        }
      },
      "additionalProperties": true
    },
    "actor": {
      "type": "object",
      "required": [
        "actor_id",
        "role"
      ],
      "properties": {
        "actor_id": {
          "type": "string",
          "minLength": 1
        },
        "role": {
          "enum": [
            "owner",
            "system",
            "auditor"
          ]
        },
        "identity_assurance": {
          "type": "string"
        }
      },
      "additionalProperties": true
    },
    "action": {
      "enum": [
        "approve",
        "reject",
        "request_revision",
        "request_evidence",
        "defer",
        "investigate",
        "escalate",
        "acknowledge",
        "expire",
        "supersede"
      ]
    },
    "occurred_at": {
      "type": "string",
      "format": "date-time"
    },
    "reason": {
      "type": "string"
    },
    "scope": {
      "type": "object",
      "minProperties": 1,
      "additionalProperties": true
    },
    "valid_until": {
      "type": [
        "string",
        "null"
      ],
      "format": "date-time"
    },
    "supersedes_event_id": {
      "type": [
        "string",
        "null"
      ]
    },
    "evidence_refs": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1
      }
    },
    "policy_version": {
      "type": "string",
      "minLength": 1
    },
    "correlation_id": {
      "type": "string",
      "minLength": 1
    },
    "previous_hash": {
      "type": "string",
      "pattern": "^[a-f0-9]{64}$"
    },
    "record_hash": {
      "type": "string",
      "pattern": "^[a-f0-9]{64}$"
    }
  }
}

```

## 11. Actual event data — `data/events.jsonl`

```json
{"action":"approve","actor":{"actor_id":"human-owner","identity_assurance":"explicit approval in project conversation; not cryptographically signed","role":"owner"},"correlation_id":"DGS-RATIFICATION-2026-11-30-001","decision_id":"DOSA-CONST-RATIFY-2026-11-30-001","event_id":"DOSA-CONST-RATIFY-2026-11-30-001","evidence_refs":["github:commit:3337bb3860c9da400b062377b1fdd8fd5bd05fee","github:blob:42ab6a0dbe4c9a65f9b6e83fcf18c16192fc2c72","conversation:explicit-owner-ratification"],"occurred_at":"2026-11-30T22:47:28+03:30","policy_version":"0.1.0","previous_hash":"0000000000000000000000000000000000000000000000000000000000000000","proposal_id":"MSEI-DOSA-GOV-001-v0.1.0","reason":"Explicit Human Owner ratification of the exact MSEI-DOSA-GOV-001 version 0.1.0 content identified by the source commit and blob SHA.","record_hash":"e37c4fb17a3d71131a3552a48a5ea9e8e756bb13fc14f4fd50bc89141941a5d3","registry_version":"0.2.0","report_id":"DOSA-GOV-OWNER-RATIFICATION-001","scope":{"constitution_id":"MSEI-DOSA-GOV-001","effect":"Ratifies governance policy and authority boundaries for the DGS/MSEI pilot","effective_from":"2026-11-30T22:47:28+03:30","exclusions":["does not authorize PR merge","does not activate GitHub branch protection","does not grant agent write privileges","does not certify production readiness"],"version":"0.1.0"},"sequence":1,"source":{"content_blob_sha":"42ab6a0dbe4c9a65f9b6e83fcf18c16192fc2c72","path":"docs/governance/DOSA-Governance-Constitution-v0.1.md","ref":"3337bb3860c9da400b062377b1fdd8fd5bd05fee","repository":"FreeFarOrg/MSEI-Pilot"}}

```

## 12. Required independent verdict

The auditor must inspect the embedded source and execute the tests independently. Record:

- Verdict: PASS / CONDITIONAL_PASS / FAIL / NOT_VERIFIABLE
- Exact source/test commit reviewed:
- Source inspected: Yes/No
- Independent clean execution: Yes/No/Partial
- Tests passed:
- Schema validation:
- N01-T08:
- Baseline differential:
- Auditor identity and runtime:
- Material gaps:
- Recommendation:

A provider/model name difference alone is not proof of independence. Do not claim tests were run if the environment only inspected this document.

## 13. Governance boundary

Retain `FIX_IMPLEMENTED_UNVERIFIED` until a credible independent report is received and reconciled. CI success does not authorize closure. PR #6 remains open, draft and unmerged. N-02/N-03 remain frozen.
