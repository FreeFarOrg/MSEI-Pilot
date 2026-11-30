import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from dgs.policy import EmergencyHold, evaluate
from dgs.registry_adapter import verify_registry, _record_hash, GENESIS_HASH
from dgs.report import build_report


NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def registry_row(event_id="E-1"):
    row = {
        "registry_version": "0.2.0", "sequence": 1, "event_id": event_id,
        "decision_id": "D-1", "report_id": "R-1", "proposal_id": "P-1",
        "source": {"system": "test", "ref": "fixture"},
        "actor": {"type": "human", "id": "owner-fixture"},
        "occurred_at": "2026-11-30T12:00:00Z",
        "scope": {"resource": "fixture", "expires_at": "2026-12-01T00:00:00Z"},
        "action": "acknowledge", "previous_hash": GENESIS_HASH,
    }
    row["record_hash"] = _record_hash(row)
    return row


def request(**overrides):
    value = {
        "action": "registry.read",
        "agent": {"agent_id": "dgs-local", "role": "supervisor",
                  "active": True, "tools": ["registry.read"]},
        "task": {"task_id": "test-task", "expires_at": "2026-12-01T00:00:00Z"},
        "evidence_refs": ["fixture:one"],
        "policy_version": "0.1.0",
    }
    value.update(overrides)
    return value


class PolicyTests(unittest.TestCase):
    def test_allowed_read_only_action(self):
        self.assertEqual(evaluate(request(), now=NOW)["decision"], "ALLOW")

    def test_malformed_action_fails_closed(self):
        self.assertEqual(evaluate(request(action=[]), now=NOW)["decision"], "DENY")

    def test_forbidden_github_write(self):
        result = evaluate(request(action="github.write"), now=NOW)
        self.assertEqual(result["decision"], "DENY")
        self.assertIn("action_constitutionally_forbidden_for_agents", result["reason_codes"])

    def test_unknown_action_fails_closed(self):
        self.assertEqual(evaluate(request(action="shell.root"), now=NOW)["decision"], "DENY")

    def test_unknown_identity_denied(self):
        result = evaluate(request(agent={"agent_id": "rogue", "role": "supervisor",
                                         "active": True, "tools": ["registry.read"]}), now=NOW)
        self.assertEqual(result["decision"], "DENY")

    def test_missing_evidence_holds(self):
        self.assertEqual(evaluate(request(evidence_refs=[]), now=NOW)["decision"], "HOLD")

    def test_expired_task_holds(self):
        expired = request(task={"task_id": "old", "expires_at": "2026-11-29T00:00:00Z"})
        self.assertEqual(evaluate(expired, now=NOW)["decision"], "HOLD")

    def test_unknown_policy_version_holds(self):
        self.assertEqual(evaluate(request(policy_version="9.9"), now=NOW)["decision"], "HOLD")

    def test_agent_cannot_resume_emergency_hold(self):
        hold = EmergencyHold()
        hold.stop(hold_id="H-1", reason="fixture trigger", actor_role="policy_engine")
        self.assertEqual(hold.resume(actor_role="supervisor", decision_ref="D-1")["decision"], "DENY")
        self.assertTrue(hold.active)

    def test_owner_can_resume_with_decision_reference(self):
        hold = EmergencyHold()
        hold.stop(hold_id="H-2", reason="fixture trigger", actor_role="policy_engine")
        self.assertEqual(hold.resume(actor_role="human_owner", decision_ref="D-2")["decision"], "ALLOW")
        self.assertFalse(hold.active)

    def test_registry_verifier_is_read_only_and_validates_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.jsonl"
            row = registry_row()
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            before = path.read_bytes()
            result = verify_registry(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["mode"], "read_only")
            self.assertEqual(path.read_bytes(), before)

    def test_registry_empty_is_not_an_allow(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            result = verify_registry(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["decision"], "HOLD")
            self.assertEqual(result["reason"], "registry_empty_no_decisions_to_verify")

    def test_registry_rejects_unhashable_event_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.jsonl"
            row = registry_row(event_id=["bad"])
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing_or_invalid_event_id"):
                verify_registry(path)

    def test_registry_rejects_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.jsonl"
            path.write_text('{"sequence":1,"sequence":1}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid_or_ambiguous_json_line"):
                verify_registry(path)

    def test_report_separates_claims_and_has_no_owner_decision(self):
        report = build_report(
            report_id="R-1", generated_at="2026-11-30T12:00:00Z",
            policy_version="0.1.0", evidence=[{"evidence_id": "E-1"}],
            items=[{"class": "observed_fact", "statement": "PR is draft", "evidence_refs": ["E-1"]},
                   {"class": "recommendation", "statement": "Keep under review", "evidence_refs": ["E-1"]}],
        )
        self.assertIsNone(report["owner_decision"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual(len(report["items"]), 2)

    def test_report_rejects_unlinked_claim(self):
        with self.assertRaisesRegex(ValueError, "evidence_reference_unknown"):
            build_report(report_id="R-2", generated_at="2026-11-30T12:00:00Z",
                         policy_version="0.1.0", evidence=[],
                         items=[{"class": "agent_claim", "statement": "done", "evidence_refs": ["E-missing"]}])

    def test_report_rejects_malformed_evidence_id(self):
        with self.assertRaisesRegex(ValueError, "evidence_id_invalid"):
            build_report(report_id="R-3", generated_at="2026-11-30T12:00:00Z",
                         policy_version="0.1.0", evidence=[{"evidence_id": []}],
                         items=[])

    def test_registry_rejects_malformed_action_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.jsonl"
            row = registry_row()
            row["action"] = ["approve"]
            row["record_hash"] = _record_hash(row)
            path.write_text(json.dumps(row) + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported_action"):
                verify_registry(path)

    def test_report_rejects_malformed_class_type(self):
        with self.assertRaisesRegex(ValueError, "report_item_class_invalid"):
            build_report(report_id="R-4", generated_at="2026-11-30T12:00:00Z",
                         policy_version="0.1.0", evidence=[{"evidence_id": "E-1"}],
                         items=[{"class": [], "statement": "bad", "evidence_refs": ["E-1"]}])

    def test_registry_tamper_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.jsonl"
            row = registry_row()
            row["action"] = "approve"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record_hash_mismatch"):
                verify_registry(path)


if __name__ == "__main__":
    unittest.main()
