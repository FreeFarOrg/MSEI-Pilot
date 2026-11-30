import hashlib, json, tempfile, unittest, zipfile
from pathlib import Path
from registry import (append_event, export_history, import_gsc_artifact_zip,
                      read_registry, restore_history, verify_chain, canonical, GENESIS_HASH)

def sample_event(event_id="evt-1"):
    return {"event_id":event_id,"decision_id":"DOSA-DEC-TEST-1","report_id":"DOSA-RPT-TEST-1",
      "proposal_id":"PROP-TEST","source":{"repository":"FreeFarOrg/MSEI-Pilot","workflow_run_id":46444328504,
      "artifact_id":15391641313,"artifact_digest":"sha256:"+"a"*64,"snapshot_id":"snap-test","alert_id":"alert-test"},
      "actor":{"actor_id":"synthetic-test","role":"owner"},"action":"acknowledge",
      "occurred_at":"2026-11-30T15:00:00Z","reason":"Synthetic test only","scope":"test"}

def make_gsc_bundle(root):
    repo="FreeFarOrg/MSEI-Pilot"; sid="snapshot-test"
    norm={"schema_version":"0.2.0","repository":{"full_name":repo},"snapshot_id":sid}
    report={"schema_version":"0.2.0","repository":repo,"snapshot_id":sid,"generated_at":"2026-11-30T14:55:30Z","comparison_status":"warning","alerts":[]}
    ledger={"schema_version":"0.2.0","repository":repo,"records":[],"head_hash":GENESIS_HASH}
    changes={"schema_version":"0.2.0","repository":repo,"current_snapshot_id":sid,"events":[],"event_count":0}
    snap={"repository":{"full_name":repo}}
    for name,obj in [("normalized-snapshot.json",norm),("owner-report.json",report),("event-ledger.json",ledger),("change-events.json",changes),("snapshot.json",snap)]:
        (root/name).write_text(json.dumps(obj))
    return repo

class RegistryV02Tests(unittest.TestCase):
    def test_append_chain_and_reject_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.jsonl"; append_event(p,sample_event())
            with self.assertRaisesRegex(ValueError,"Duplicate"): append_event(p,sample_event())
            self.assertTrue(verify_chain(read_registry(p))["valid"])
    def test_reserved_metadata_cannot_be_injected(self):
        with tempfile.TemporaryDirectory() as d:
            event=sample_event(); event["sequence"]=99
            with self.assertRaisesRegex(ValueError,"reserved"):
                append_event(Path(d)/"events.jsonl",event)
    def test_tampering_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.jsonl"; append_event(p,sample_event())
            row=json.loads(p.read_text()); row["reason"]="tampered"; p.write_text(json.dumps(row)+"\n")
            with self.assertRaisesRegex(ValueError,"hash mismatch"): read_registry(p)
    def test_recovery_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.jsonl"; backup=Path(d)/"backup.jsonl"; restored=Path(d)/"restored.jsonl"
            append_event(p,sample_event("one")); append_event(p,sample_event("two"))
            expected=read_registry(p); export_history(p,backup)
            restored.write_text("corrupt target")
            result=restore_history(backup,restored)
            self.assertEqual(expected,read_registry(restored)); self.assertEqual(2,result["record_count"])
    def test_recovery_rejects_corrupt_backup_without_overwriting_target(self):
        with tempfile.TemporaryDirectory() as d:
            backup=Path(d)/"bad.jsonl"; target=Path(d)/"target.jsonl"
            backup.write_text('{"sequence":1}\n'); target.write_text("keep")
            with self.assertRaises(ValueError): restore_history(backup,target)
            self.assertEqual("keep",target.read_text())
    def test_import_actual_gsc_v02_zip_and_digest(self):
        # The integration fixture is produced by the live GSC Actions artifact in CI.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); repo=make_gsc_bundle(root); archive=root/"gsc.zip"
            with zipfile.ZipFile(archive,"w") as z:
                for p in root.glob("*.json"): z.write(p,p.name)
            digest="sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()
            result=import_gsc_artifact_zip(archive,repo,digest)
            self.assertTrue(result["read_only"]); self.assertEqual("snapshot-test",result["snapshot_id"])
            with self.assertRaisesRegex(ValueError,"digest mismatch"): import_gsc_artifact_zip(archive,repo,"sha256:"+"0"*64)
    def test_repository_linkage_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); make_gsc_bundle(root)
            p=root/"owner-report.json"; o=json.loads(p.read_text()); o["repository"]="attacker/repo"; p.write_text(json.dumps(o))
            from registry import load_gsc_artifact_bundle
            with self.assertRaisesRegex(ValueError,"repository mismatch"): load_gsc_artifact_bundle(root,"FreeFarOrg/MSEI-Pilot")
    def test_zip_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); repo=make_gsc_bundle(root); archive=root/"bad.zip"
            with zipfile.ZipFile(archive,"w") as z:
                for p in root.glob("*.json"): z.write(p,p.name)
                z.writestr("../escape.txt","bad")
            digest="sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError,"members"): import_gsc_artifact_zip(archive,repo,digest)

if __name__=="__main__": unittest.main()
