import unittest
from gsc import normalize_snapshot,compare_snapshots,append_event_ledger,verify_ledger,GENESIS_HASH
from alerts import build_owner_report
def fixture(ts,branch_sha="abc",protected=True,pr_draft=True,conclusion="success",complete=True):
 return {"captured_at":ts,"repository":{"full_name":"FreeFarOrg/MSEI-Pilot","default_branch":"main","visibility":"public","archived":False},"scope":{},
 "coverage":{"branches":{"complete":True,"scope":"all"},"pull_requests":{"complete":complete,"scope":"all"},"issues":{"complete":complete,"scope":"all"},
 "workflow_runs":{"complete":False,"scope":"latest_100"},"commits":{"complete":False,"scope":"latest_20"}},
 "branches":[{"name":"main","sha":branch_sha,"protected":protected}],"pull_requests":[{"number":2,"state":"open","draft":pr_draft,"base":"main","head_sha":"def"}],
 "issues":[{"number":10,"state":"open","title":"Test"}],"workflow_runs":[{"id":99,"status":"completed","conclusion":conclusion}],"commits":[{"sha":"abc123","message":"Initial"}]}
class GscV02Tests(unittest.TestCase):
 def test_snapshot_hash_ignores_time(self):
  self.assertEqual(normalize_snapshot(fixture("2026-11-30T08:00:00Z"))["snapshot_id"],normalize_snapshot(fixture("2026-11-30T09:00:00Z"))["snapshot_id"])
 def test_snapshot_hash_changes_with_content(self):
  self.assertNotEqual(normalize_snapshot(fixture("2026-11-30T08:00:00Z"))["snapshot_id"],normalize_snapshot(fixture("2026-11-30T09:00:00Z",branch_sha="xyz"))["snapshot_id"])
 def test_branch_change_detected(self):
  d=compare_snapshots(fixture("2026-11-30T08:00:00Z"),fixture("2026-11-30T09:00:00Z",branch_sha="new"))
  self.assertTrue(any(e["collection"]=="branches" for e in d["events"]))
 def test_workflow_failure_alert(self):
  a=fixture("2026-11-30T09:00:00Z",conclusion="failure"); d=compare_snapshots(fixture("2026-11-30T08:00:00Z"),a)
  r=build_owner_report(normalize_snapshot(a),d); self.assertEqual(r["severity_counts"]["high"],1); self.assertEqual(r["alerts"][0]["execution_authority"],"none")
 def test_unprotected_default_branch_critical(self):
  a=fixture("2026-11-30T09:00:00Z",protected=False); d=compare_snapshots(fixture("2026-11-30T08:00:00Z"),a)
  self.assertEqual(build_owner_report(normalize_snapshot(a),d)["severity_counts"]["critical"],1)
 def test_ready_pr_medium_alert(self):
  a=fixture("2026-11-30T09:00:00Z",pr_draft=False); d=compare_snapshots(fixture("2026-11-30T08:00:00Z"),a)
  self.assertEqual(build_owner_report(normalize_snapshot(a),d)["severity_counts"]["medium"],1)
 def test_ordinary_commit_no_alert(self):
  a=fixture("2026-11-30T09:00:00Z"); a["commits"].append({"sha":"new","message":"routine"})
  self.assertEqual(build_owner_report(normalize_snapshot(a),compare_snapshots(fixture("2026-11-30T08:00:00Z"),a))["alert_count"],0)
 def test_ledger_append_and_verify(self):
  e={"event_id":"GSC-ABC","source":"test","observed_at":"2026-11-30T09:00:00Z"}; l=append_event_ledger("FreeFarOrg/MSEI-Pilot",None,[e]); verify_ledger(l)
  self.assertEqual(l["records"][0]["sequence"],1); self.assertNotEqual(l["head_hash"],GENESIS_HASH)
 def test_ledger_duplicate_not_appended(self):
  e={"event_id":"GSC-ABC"}; l=append_event_ledger("FreeFarOrg/MSEI-Pilot",None,[e])
  self.assertEqual(len(append_event_ledger("FreeFarOrg/MSEI-Pilot",l,[e])["records"]),1)
 def test_ledger_tampering_detected(self):
  l=append_event_ledger("FreeFarOrg/MSEI-Pilot",None,[{"event_id":"GSC-ABC","source":"test"}]); l["records"][0]["event"]["source"]="forged"
  with self.assertRaisesRegex(ValueError,"hash mismatch"): verify_ledger(l)
 def test_ledger_cross_repo_rejected(self):
  l=append_event_ledger("FreeFarOrg/MSEI-Pilot",None,[])
  with self.assertRaisesRegex(ValueError,"different repository"): append_event_ledger("other/repo",l,[])
 def test_removal_requires_complete_coverage(self):
  a=fixture("2026-11-30T09:00:00Z",complete=False); a["issues"]=[]
  d=compare_snapshots(fixture("2026-11-30T08:00:00Z"),a)
  self.assertFalse(any(e["event_type"]=="removed" for e in d["events"])); self.assertTrue(d["coverage_warnings"])
 def test_timezone_required(self):
  a=fixture("2026-11-30T08:00:00Z"); a["captured_at"]="2026-11-30T08:00:00"
  with self.assertRaisesRegex(ValueError,"timezone"): normalize_snapshot(a)
if __name__=="__main__": unittest.main()
