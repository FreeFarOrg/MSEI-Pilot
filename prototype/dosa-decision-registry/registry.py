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
