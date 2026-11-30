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
