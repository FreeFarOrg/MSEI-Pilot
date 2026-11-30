"""DOSA Decision Registry v0.2: append-only events and verified GSC evidence import."""
from __future__ import annotations
import hashlib, json, os, tempfile, zipfile
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64
ACTIONS = {"approve","reject","request_revision","request_evidence","defer","investigate","escalate","acknowledge","expire","supersede"}
GSC_FILES = {"normalized-snapshot.json","event-ledger.json","change-events.json","snapshot.json","owner-report.json"}
MAX_ARCHIVE_BYTES = 20 * 1024 * 1024
MAX_MEMBER_BYTES = 5 * 1024 * 1024

def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def record_hash(record: dict[str, Any]) -> str:
    return sha256_bytes(canonical({k:v for k,v in record.items() if k != "record_hash"}))

def verify_chain(records: list[dict[str, Any]]) -> dict[str, Any]:
    previous, seen = GENESIS_HASH, set()
    for seq, row in enumerate(records, 1):
        if row.get("sequence") != seq: raise ValueError(f"Invalid sequence at record {seq}.")
        event_id = row.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in seen: raise ValueError(f"Missing or duplicate event_id at record {seq}.")
        if row.get("previous_hash") != previous: raise ValueError(f"Broken previous_hash at record {seq}.")
        if row.get("record_hash") != record_hash(row): raise ValueError(f"record_hash mismatch at record {seq}.")
        seen.add(event_id); previous = row["record_hash"]
    return {"valid": True, "record_count": len(records), "head_hash": previous}

def read_registry(path: str | Path) -> list[dict[str, Any]]:
    target=Path(path)
    if not target.exists(): return []
    rows=[]
    for n,line in enumerate(target.read_text(encoding="utf-8").splitlines(),1):
        if line.strip():
            try: value=json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f"Invalid JSON at line {n}.") from exc
            if not isinstance(value,dict): raise ValueError(f"Registry line {n} is not an object.")
            rows.append(value)
    verify_chain(rows)
    return rows

def append_event(path: str | Path, event: dict[str, Any]) -> dict[str, Any]:
    reserved={"registry_version","sequence","previous_hash","record_hash"}
    if reserved.intersection(event): raise ValueError("Event contains reserved registry metadata fields.")
    allowed={"event_id","decision_id","report_id","proposal_id","source","actor","action","occurred_at","reason","scope","valid_until","supersedes_event_id"}
    if set(event)-allowed: raise ValueError("Event contains unsupported fields.")
    if event.get("action") not in ACTIONS: raise ValueError("Unsupported registry action.")
    if not isinstance(event.get("source"),dict) or not isinstance(event.get("actor"),dict): raise ValueError("source and actor must be objects.")
    required=("event_id","decision_id","report_id","proposal_id","source","actor","occurred_at","scope")
    if any(not event.get(k) for k in required): raise ValueError("Missing required event fields.")
    target=Path(path); target.parent.mkdir(parents=True,exist_ok=True)
    lock=target.with_suffix(target.suffix+".lock")
    try: fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError as exc: raise RuntimeError("Registry is locked by another writer; retry later.") from exc
    try:
        os.write(fd,str(os.getpid()).encode()); os.fsync(fd); os.close(fd)
        rows=read_registry(target)
        if any(x["event_id"]==event["event_id"] for x in rows): raise ValueError("Duplicate event_id.")
        row={"registry_version":"0.2.0","sequence":len(rows)+1,**event,
             "previous_hash":rows[-1]["record_hash"] if rows else GENESIS_HASH}
        row["record_hash"]=record_hash(row)
        with target.open("a",encoding="utf-8") as stream:
            stream.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+"\n")
            stream.flush(); os.fsync(stream.fileno())
        return row
    finally:
        try: os.close(fd)
        except OSError: pass
        try: lock.unlink()
        except FileNotFoundError: pass

def verify_gsc_ledger(ledger: dict[str, Any]) -> dict[str, Any]:
    if ledger.get("schema_version") != "0.2.0": raise ValueError("Unsupported GSC event-ledger schema.")
    previous=GENESIS_HASH
    records=ledger.get("records")
    if not isinstance(records,list): raise ValueError("GSC ledger records must be an array.")
    for seq,row in enumerate(records,1):
        if not isinstance(row,dict): raise ValueError(f"GSC ledger record {seq} must be an object.")
        if row.get("sequence") != seq or row.get("previous_hash") != previous: raise ValueError(f"GSC ledger chain break at record {seq}.")
        if row.get("record_hash") != record_hash(row): raise ValueError(f"GSC ledger hash mismatch at record {seq}.")
        previous=row["record_hash"]
    if ledger.get("head_hash") != previous: raise ValueError("GSC ledger head hash mismatch.")
    return {"valid":True,"record_count":len(records),"head_hash":previous}

def load_gsc_artifact_bundle(directory: str | Path, expected_repository: str) -> dict[str, Any]:
    root=Path(directory)
    if not root.is_dir(): raise ValueError("Artifact bundle directory does not exist.")
    if {p.name for p in root.iterdir() if p.is_file()} != GSC_FILES: raise ValueError("GSC bundle must contain exactly the five v0.2 artifact files.")
    data={}
    for name in GSC_FILES:
        value=json.loads((root/name).read_text(encoding="utf-8"))
        if not isinstance(value,dict): raise ValueError(f"{name} must contain a JSON object.")
        data[name]=value
    norm,report,ledger,changes,snapshot=(data[k] for k in ("normalized-snapshot.json","owner-report.json","event-ledger.json","change-events.json","snapshot.json"))
    repos={report.get("repository"),norm.get("repository",{}).get("full_name"),ledger.get("repository"),changes.get("repository"),snapshot.get("repository",{}).get("full_name")}
    if repos != {expected_repository}: raise ValueError("GSC repository mismatch across artifact files.")
    sid=norm.get("snapshot_id")
    if not sid or report.get("snapshot_id") != sid or changes.get("current_snapshot_id") != sid: raise ValueError("GSC snapshot linkage mismatch.")
    if norm.get("schema_version") != "0.2.0" or report.get("schema_version") != "0.2.0": raise ValueError("Unsupported GSC artifact schema.")
    ledger_status=verify_gsc_ledger(ledger)
    events=changes.get("events")
    if not isinstance(events,list) or changes.get("event_count") != len(events): raise ValueError("GSC change-event count mismatch.")
    return {"read_only":True,"repository":expected_repository,"snapshot_id":sid,
            "generated_at":report.get("generated_at"),"comparison_status":report.get("comparison_status"),
            "owner_report":report,"event_ledger":ledger,"normalized_snapshot":norm,
            "snapshot":snapshot,"change_events":changes,"ledger_verification":ledger_status}

def import_gsc_artifact_zip(zip_path: str | Path, expected_repository: str, expected_digest: str) -> dict[str, Any]:
    archive=Path(zip_path)
    raw=archive.read_bytes()
    if len(raw)>MAX_ARCHIVE_BYTES: raise ValueError("GSC artifact ZIP exceeds size limit.")
    actual="sha256:"+sha256_bytes(raw)
    if actual != expected_digest: raise ValueError("GSC artifact ZIP digest mismatch.")
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with zipfile.ZipFile(archive) as zf:
            names=zf.namelist()
            if set(names) != GSC_FILES or len(names) != len(GSC_FILES): raise ValueError("Unexpected or duplicate ZIP members.")
            for info in zf.infolist():
                p=Path(info.filename)
                if p.is_absolute() or ".." in p.parts or len(p.parts)!=1 or info.file_size>MAX_MEMBER_BYTES: raise ValueError("Unsafe ZIP member.")
                dest=root/info.filename
                with dest.open("wb") as out: out.write(zf.read(info))
        result=load_gsc_artifact_bundle(root,expected_repository)
    result["artifact_digest"]=actual
    result["artifact_size_bytes"]=len(raw)
    return result

def export_history(path: str | Path, destination: str | Path) -> dict[str, Any]:
    rows=read_registry(path)
    payload=b"".join((json.dumps(x,sort_keys=True,ensure_ascii=False)+"\n").encode() for x in rows)
    dest=Path(destination); dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("wb") as f: f.write(payload); f.flush(); os.fsync(f.fileno())
    return {"record_count":len(rows),"head_hash":verify_chain(rows)["head_hash"],"sha256":sha256_bytes(payload)}

def restore_history(backup: str | Path, destination: str | Path) -> dict[str, Any]:
    rows=read_registry(backup)
    payload=Path(backup).read_bytes()
    dest=Path(destination); dest.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=dest.name+".",dir=dest.parent)
    try:
        with os.fdopen(fd,"wb") as f: f.write(payload); f.flush(); os.fsync(f.fileno())
        # Verify the temporary copy before replacing the target.
        verify_chain(read_registry(tmp))
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return {"restored":True,"record_count":len(rows),"head_hash":verify_chain(rows)["head_hash"]}
