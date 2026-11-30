import json
import tempfile
import unittest
from pathlib import Path

from owner_decisions import (
    append_audit_event, apply_owner_event, deadline_status, initial_decision, replay_owner_events,
)


class OwnerDecisionLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.decision = initial_decision(
            "DEC-100", "2026-11-30T08:00:00Z",
            "2026-12-01T08:00:00Z", "2026-12-03T08:00:00Z"
        )

    def event(self, action, **extra):
        return {
            "event_id": extra.pop("event_id", f"EV-{action}"),
            "decision_id": "DEC-100",
            "actor": extra.pop("actor", "owner"),
            "action": action,
            "occurred_at": extra.pop("occurred_at", "2026-11-30T09:00:00Z"),
            **extra,
        }

    def test_initial_state_is_pending_and_never_authorizes_execution(self):
        self.assertEqual(self.decision["decision_state"], "pending_owner")
        self.assertFalse(self.decision["execution_authorized"])
        self.assertEqual(self.decision["no_response_effect"], "remain_pending_no_action")

    def test_approve_records_owner_and_does_not_execute(self):
        result = apply_owner_event(self.decision, self.event("approve"))
        self.assertEqual(result["decision_state"], "approved")
        self.assertEqual(result["owner_response"]["actor"], "owner")
        self.assertFalse(result["execution_authorized"])

    def test_reject_requires_reason(self):
        with self.assertRaisesRegex(ValueError, "requires a reason"):
            apply_owner_event(self.decision, self.event("reject"))
        result = apply_owner_event(self.decision, self.event("reject", reason="Insufficient evidence"))
        self.assertEqual(result["decision_state"], "rejected")

    def test_defer_requires_valid_new_deadline(self):
        with self.assertRaisesRegex(ValueError, "requires new_response_due_at"):
            apply_owner_event(self.decision, self.event("defer"))
        result = apply_owner_event(
            self.decision,
            self.event("defer", new_response_due_at="2026-12-02T08:00:00Z")
        )
        self.assertEqual(result["decision_state"], "deferred")
        self.assertEqual(result["response_due_at"], "2026-12-02T08:00:00Z")

    def test_defer_cannot_extend_beyond_expiry(self):
        with self.assertRaisesRegex(ValueError, "no later than expiry"):
            apply_owner_event(
                self.decision,
                self.event("defer", new_response_due_at="2026-12-04T08:00:00Z")
            )

    def test_request_revision_requires_reason(self):
        with self.assertRaisesRegex(ValueError, "request_revision requires a reason"):
            apply_owner_event(self.decision, self.event("request_revision"))
        result = apply_owner_event(
            self.decision, self.event("request_revision", reason="Acceptance criteria are incomplete")
        )
        self.assertEqual(result["decision_state"], "revision_requested")

    def test_request_evidence_requires_reason(self):
        with self.assertRaisesRegex(ValueError, "requires a reason"):
            apply_owner_event(self.decision, self.event("request_evidence"))
        result = apply_owner_event(
            self.decision, self.event("request_evidence", reason="Attach failing test log")
        )
        self.assertEqual(result["decision_state"], "evidence_requested")

    def test_non_owner_cannot_decide(self):
        with self.assertRaisesRegex(ValueError, "Only the owner"):
            apply_owner_event(self.decision, self.event("approve", actor="builder"))

    def test_late_owner_approval_expires_instead(self):
        result = apply_owner_event(
            self.decision,
            self.event("approve", occurred_at="2026-12-03T08:00:00Z")
        )
        self.assertEqual(result["decision_state"], "expired")
        self.assertFalse(result["execution_authorized"])

    def test_system_cannot_expire_early(self):
        with self.assertRaisesRegex(ValueError, "before expires_at"):
            apply_owner_event(
                self.decision,
                self.event("expire", actor="system", occurred_at="2026-12-02T08:00:00Z")
            )

    def test_duplicate_event_is_idempotent(self):
        event = self.event("defer", new_response_due_at="2026-12-02T08:00:00Z")
        first = apply_owner_event(self.decision, event)
        replay = apply_owner_event(first, event)
        self.assertEqual(first, replay)

    def test_old_event_replay_after_newer_event_does_not_revert_state(self):
        first_event = self.event("defer", event_id="EV-DEFER-1", new_response_due_at="2026-12-02T08:00:00Z")
        first = apply_owner_event(self.decision, first_event)
        second_event = self.event("request_evidence", event_id="EV-EVIDENCE-2",
                                  occurred_at="2026-11-30T10:00:00Z", reason="Need verifier log")
        second = apply_owner_event(first, second_event)
        replay = apply_owner_event(second, first_event)
        self.assertEqual(replay["decision_state"], "evidence_requested")
        self.assertEqual(replay["last_event_id"], "EV-EVIDENCE-2")

    def test_event_time_cannot_move_backwards(self):
        newer = self.event("defer", event_id="EV-LATER", occurred_at="2026-11-30T11:00:00Z",
                           new_response_due_at="2026-12-02T08:00:00Z")
        state = apply_owner_event(self.decision, newer)
        older = self.event("request_evidence", event_id="EV-OLDER", occurred_at="2026-11-30T10:00:00Z",
                           reason="Evidence needed")
        with self.assertRaisesRegex(ValueError, "cannot move backwards"):
            apply_owner_event(state, older)

    def test_deadline_status_flags_overdue_without_implicit_approval_or_expiry(self):
        result = deadline_status(self.decision, "2026-12-02T08:00:00Z")
        self.assertTrue(result["response_overdue"])
        self.assertFalse(result["expiry_due"])
        self.assertTrue(result["still_pending"])
        self.assertEqual(self.decision["decision_state"], "pending_owner")

    def test_late_event_replay_is_idempotent_after_system_expiry(self):
        late = self.event("approve", event_id="EV-LATE-APPROVE",
                          occurred_at="2026-12-03T08:00:00Z")
        expired = apply_owner_event(self.decision, late)
        replay = apply_owner_event(expired, late)
        self.assertEqual(replay, expired)

    def test_terminal_decision_cannot_be_overwritten(self):
        approved = apply_owner_event(self.decision, self.event("approve"))
        with self.assertRaisesRegex(ValueError, "terminal"):
            apply_owner_event(approved, self.event("reject", event_id="EV-REJECT-2", reason="Changed mind"))

    def test_event_must_target_correct_decision(self):
        event = self.event("approve")
        event["decision_id"] = "DEC-OTHER"
        with self.assertRaisesRegex(ValueError, "does not match"):
            apply_owner_event(self.decision, event)

    def test_replay_rebuilds_state_from_event_log(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            first = self.event("defer", event_id="EV-1",
                               new_response_due_at="2026-12-02T08:00:00Z")
            second = self.event("request_evidence", event_id="EV-2",
                                occurred_at="2026-11-30T10:00:00Z", reason="Need test log")
            append_audit_event(path, first)
            append_audit_event(path, second)
            state = replay_owner_events(self.decision, path)
            self.assertEqual(state["decision_state"], "evidence_requested")
            self.assertEqual(state["last_event_id"], "EV-2")

    def test_replay_rejects_duplicate_event_ids_in_log(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            event = self.event("defer", new_response_due_at="2026-12-02T08:00:00Z")
            append_audit_event(path, event)
            append_audit_event(path, event)
            with self.assertRaisesRegex(ValueError, "Duplicate event_id"):
                replay_owner_events(self.decision, path)

    def test_audit_writer_appends_without_replacing_prior_events(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            append_audit_event(path, {"event_id": "1", "action": "defer"})
            append_audit_event(path, {"event_id": "2", "action": "approve"})
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual([json.loads(line)["event_id"] for line in lines], ["1", "2"])


if __name__ == "__main__":
    unittest.main()
