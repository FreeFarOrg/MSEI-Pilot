import json
import unittest
from pathlib import Path
from engine import assess

FIXTURE = Path(__file__).parents[1] / "fixtures" / "scenario-mixed.json"

class DosaDryRunTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_mixed_scenario_detects_data_conflict(self):
        report = assess(self.data)
        self.assertEqual(report["data_quality"]["status"], "conflicted")
        self.assertEqual(report["executive_summary"]["delivery_status"], "unknown")

    def test_unverified_completion_never_becomes_verified(self):
        report = assess(self.data)
        task = next(x for x in report["work_items"] if x["work_item_id"] == "TASK-17")
        self.assertEqual(task["status"], "completed_unverified")
        self.assertNotEqual(task["status"], "completed_verified")

    def test_failed_ci_and_reviewer_disagreement_are_reported(self):
        report = assess(self.data)
        titles = {r["title"] for r in report["risks"]}
        self.assertIn("Automated check failed", titles)
        self.assertIn("Independent review disagreement", titles)

    def test_decision_waits_for_owner_and_silence_is_not_consent(self):
        report = assess(self.data)
        decision = report["decisions"][0]
        self.assertEqual(decision["decision_state"], "pending_owner")
        self.assertEqual(decision["no_response_effect"], "remain_pending_no_action")
        self.assertIsNone(decision["owner_response"])

    def test_blocked_state_has_precedence_over_unverified_claim(self):
        task = self.data["tasks"][0]
        task["blocked"] = True
        report = assess(self.data)
        result = next(x for x in report["work_items"] if x["work_item_id"] == "TASK-17")
        self.assertEqual(result["status"], "blocked")

    def test_risks_only_reference_relevant_evidence_types(self):
        report = assess(self.data)
        by_id = {e["evidence_id"]: e for e in report["evidence"]}
        expected = {
            "RSK-TASK-17-DELAY": {"synthetic_issue"},
            "RSK-TASK-17-CI": {"synthetic_ci"},
            "RSK-TASK-17-UNVERIFIED": {"synthetic_builder_claim"},
            "RSK-TASK-17-REVIEW": {"synthetic_review"},
        }
        for risk in report["risks"]:
            if risk["risk_id"] in expected:
                types = {by_id[eid]["source_type"] for eid in risk["evidence_ids"]}
                self.assertEqual(types, expected[risk["risk_id"]])

    def test_task_evidence_does_not_cross_link_between_tasks(self):
        report = assess(self.data)
        task18 = next(x for x in report["work_items"] if x["work_item_id"] == "TASK-18")
        self.assertEqual(task18["evidence_ids"], ["EVD-MOCK-ISSUE-18"])
        self.assertNotIn("EVD-MOCK-ISSUE-17", task18["evidence_ids"])

    def test_duplicate_evidence_ids_are_rejected(self):
        duplicate = dict(self.data["evidence"][0])
        self.data["evidence"].append(duplicate)
        with self.assertRaisesRegex(ValueError, "Duplicate evidence_id"):
            assess(self.data)

    def test_missing_evidence_id_is_rejected(self):
        self.data["evidence"].append({"source_type": "synthetic"})
        with self.assertRaisesRegex(ValueError, "non-empty evidence_id"):
            assess(self.data)

    def test_audit_event_id_changes_for_a_new_generation_but_is_replay_stable(self):
        first = assess(self.data)["audit_events"][0]["event_id"]
        replay = assess(self.data)["audit_events"][0]["event_id"]
        self.assertEqual(first, replay)
        changed = dict(self.data)
        changed["generated_at"] = "2026-11-30T17:00:00Z"
        next_run = assess(changed)["audit_events"][0]["event_id"]
        self.assertNotEqual(first, next_run)

    def test_evidence_presence_alone_does_not_claim_high_confidence(self):
        report = assess(self.data)
        self.assertTrue(all(r["confidence"] == "low" for r in report["risks"]))

    def test_verified_completion_requires_ci_success_and_no_review_disagreement(self):
        self.data["tasks"] = [dict(self.data["tasks"][1])]
        task = self.data["tasks"][0]
        task["verified_complete"] = True
        task["ci_status"] = "success"
        report = assess(self.data)
        self.assertNotEqual(report["work_items"][0]["status"], "completed_verified")
        self.data["evidence"].append({
            "evidence_id": "EVD-VERIFIER-18",
            "source_type": "verifier_test_result",
            "test_run_id": "TEST-RUN-18",
            "retrieved_at": "2026-11-30T16:30:00Z",
            "integrity": "test_observed",
            "source_uri": "fixture://verifier/18",
            "observed_at": "2026-11-30T16:30:00Z",
            "claim_supported": "Acceptance checks passed",
            "excerpt_or_value": {"acceptance": "passed"}
        })
        task["verification_evidence_ids"] = ["EVD-VERIFIER-18"]
        report = assess(self.data)
        self.assertEqual(report["work_items"][0]["status"], "completed_verified")
        task["reviewer_disagreement"] = True
        report = assess(self.data)
        self.assertNotEqual(report["work_items"][0]["status"], "completed_verified")

    def test_no_external_actions(self):
        report = assess(self.data)
        boundary = report["execution_boundary"]
        self.assertTrue(boundary["read_only"])
        self.assertFalse(boundary["external_actions_performed"])
        self.assertFalse(boundary["owner_silence_authorizes_action"])

    def test_every_task_evidence_reference_resolves(self):
        report = assess(self.data)
        known = {e["evidence_id"] for e in report["evidence"]}
        for task in report["work_items"]:
            self.assertTrue(set(task["evidence_ids"]).issubset(known))

if __name__ == "__main__":
    unittest.main()
