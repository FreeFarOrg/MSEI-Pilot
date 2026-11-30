"""DOSA GSC v0.2: deterministic snapshot diff and hash-chained event ledger."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RESOURCE_KEYS=("branches","pull_requests","issues","workflow_runs","commits")
IDENTITY_KEYS={"branches":"name","pull_requests":"number","issues":"number","workflow_runs":"id","commits":"sha"}
GENESIS_HASH="0"*64

def _timestamp(value:str)->str:
    if not isinstance(value,str) or not value.strip(): raise ValueError("captured_at must be a non-empty ISO-8601 timestamp")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None: raise ValueError("captured_at must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def _canonical(value:Any)->str:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def _digest(value:Any)->str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()

def normalize_snapshot(raw:dict[str,Any])->dict[str,Any]:
    if not isinstance(raw,dict): raise ValueError("snapshot must be a JSON object")
    repo=raw.get("repository")
    if not isinstance(repo,dict) or not repo.get("full_name"): raise ValueError("repository.full_name is required")
    out={"schema_version":"0.2.0","captured_at":_timestamp(raw.get("captured_at")),
         "repository":{"full_name":str(repo["full_name"]),"default_branch":repo.get("default_branch"),
                       "visibility":repo.get("visibility"),"archived":repo.get("archived")},
         "scope":raw.get("scope",{}),"coverage":{}}
    coverage=raw.get("coverage",{})
    for collection in RESOURCE_KEYS:
        records=raw.get(collection,[])
        if not isinstance(records,list): raise ValueError(f"{collection} must be an array")
        key=IDENTITY_KEYS[collection]; seen=set(); clean=[]
        for item in records:
            if not isinstance(item,dict) or item.get(key) is None: raise ValueError(f"Every {collection} record requires {key}")
            identity=str(item[key])
            if identity in seen: raise ValueError(f"Duplicate {collection} identity: {identity}")
            seen.add(identity); clean.append(item)
        clean.sort(key=lambda x:str(x[key])); out[collection]=clean
        cc=coverage.get(collection,{})
        out["coverage"][collection]={"complete":bool(cc.get("complete",False)),
                                      "scope":str(cc.get("scope","unspecified")),"record_count":len(clean)}
    out["snapshot_id"]=_digest({k:v for k,v in out.items() if k not in {"captured_at","snapshot_id"}})
    return out

def compare_snapshots(previous:dict[str,Any],current:dict[str,Any])->dict[str,Any]:
    before=normalize_snapshot(previous); after=normalize_snapshot(current)
    if before["repository"]["full_name"].casefold()!=after["repository"]["full_name"].casefold():
        raise ValueError("Snapshots belong to different repositories")
    if before["captured_at"]>after["captured_at"]: raise ValueError("Current snapshot cannot predate previous snapshot")
    events=[]; warnings=[]
    def emit(kind,collection,identity,old,new):
        body={"event_type":kind,"collection":collection,"resource_id":identity,"before":old,"after":new,
              "previous_snapshot_id":before["snapshot_id"],"current_snapshot_id":after["snapshot_id"]}
        events.append({"event_id":"GSC-"+_digest(body)[:24].upper(),**body,
                       "observed_at":after["captured_at"],"source":"github_snapshot_comparison"})
    for collection in RESOURCE_KEYS:
        key=IDENTITY_KEYS[collection]
        old={str(x[key]):x for x in before[collection]}; new={str(x[key]):x for x in after[collection]}
        for identity in sorted(new.keys()-old.keys()): emit("added",collection,identity,None,new[identity])
        for identity in sorted(old.keys()&new.keys()):
            if _canonical(old[identity])!=_canonical(new[identity]): emit("changed",collection,identity,old[identity],new[identity])
        if after["coverage"][collection]["complete"]:
            for identity in sorted(old.keys()-new.keys()): emit("removed",collection,identity,old[identity],None)
        elif old.keys()-new.keys(): warnings.append(f"{collection}: removals suppressed because current coverage is incomplete")
    events.sort(key=lambda x:(x["collection"],x["resource_id"],x["event_type"]))
    return {"schema_version":"0.2.0","repository":after["repository"]["full_name"],
            "previous_snapshot_id":before["snapshot_id"],"current_snapshot_id":after["snapshot_id"],
            "compared_at":after["captured_at"],"event_count":len(events),"events":events,
            "coverage_warnings":warnings,"status":"warning" if warnings else "pass"}

def verify_ledger(ledger:dict[str,Any])->None:
    if not isinstance(ledger,dict) or ledger.get("schema_version")!="0.2.0": raise ValueError("Unsupported event ledger schema")
    head=GENESIS_HASH; seen=set()
    for index,record in enumerate(ledger.get("records",[]),start=1):
        if record.get("sequence")!=index: raise ValueError("Event ledger sequence is invalid")
        if record.get("previous_hash")!=head: raise ValueError("Event ledger hash chain is broken")
        event_id=record.get("event_id")
        if not event_id or event_id in seen: raise ValueError("Event ledger contains missing or duplicate event_id")
        seen.add(event_id); payload={k:v for k,v in record.items() if k!="record_hash"}
        expected=_digest(payload)
        if record.get("record_hash")!=expected: raise ValueError("Event ledger record hash mismatch")
        head=expected
    if ledger.get("head_hash",GENESIS_HASH)!=head: raise ValueError("Event ledger head hash mismatch")

def append_event_ledger(repository:str,previous:dict[str,Any]|None,events:list[dict[str,Any]])->dict[str,Any]:
    if previous is None: ledger={"schema_version":"0.2.0","repository":repository,"records":[],"head_hash":GENESIS_HASH}
    else:
        verify_ledger(previous)
        if previous.get("repository","").casefold()!=repository.casefold(): raise ValueError("Event ledger belongs to a different repository")
        ledger=json.loads(json.dumps(previous))
    seen={r["event_id"] for r in ledger["records"]}; head=ledger["head_hash"]
    for event in events:
        if event["event_id"] in seen: continue
        record={"sequence":len(ledger["records"])+1,"event_id":event["event_id"],"previous_hash":head,"event":event}
        record["record_hash"]=_digest(record); ledger["records"].append(record); head=record["record_hash"]; seen.add(event["event_id"])
    ledger["head_hash"]=head; verify_ledger(ledger); return ledger

def main():
    p=argparse.ArgumentParser(description="DOSA GSC v0.2")
    p.add_argument("--current",required=True); p.add_argument("--previous"); p.add_argument("--previous-ledger")
    p.add_argument("--output",required=True); p.add_argument("--ledger-output"); p.add_argument("--alerts-output")
    a=p.parse_args(); raw=json.loads(Path(a.current).read_text(encoding="utf-8")); snap=normalize_snapshot(raw)
    if a.previous: diff=compare_snapshots(json.loads(Path(a.previous).read_text(encoding="utf-8")),raw)
    else: diff={"schema_version":"0.2.0","repository":snap["repository"]["full_name"],
                "previous_snapshot_id":None,"current_snapshot_id":snap["snapshot_id"],"compared_at":snap["captured_at"],
                "event_count":0,"events":[],"coverage_warnings":["Baseline snapshot: no previous successful snapshot was available."],"status":"baseline"}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    Path(a.output).write_text(json.dumps(snap,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    Path(a.output).with_name("change-events.json").write_text(json.dumps(diff,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if a.ledger_output:
        prior=json.loads(Path(a.previous_ledger).read_text(encoding="utf-8")) if a.previous_ledger and Path(a.previous_ledger).exists() else None
        ledger=append_event_ledger(snap["repository"]["full_name"],prior,diff["events"])
        Path(a.ledger_output).write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if a.alerts_output:
        from alerts import build_owner_report
        report=build_owner_report(snap,diff)
        Path(a.alerts_output).write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

if __name__=="__main__": main()
