import copy
import unittest
from gsc import normalize_snapshot, compare_snapshots


def fixture(captured_at, *, branch_sha="abc", pr_state="open", coverage_complete=True):
    return {
        "captured_at": captured_at,
        "repository": {
            "full_name": "FreeFarOrg/MSEI-Pilot",
            "default_branch": "main",
            "visibility": "public",
            "archived": False,
        },
        "scope": {"pull_requests": "all", "issues": "all"},
        "coverage": {
            "branches": {"complete": True, "scope": "all"},
            "pull_requests": {"complete": coverage_complete, "scope": "all"},
            "issues": {"complete": coverage_complete, "scope": "all"},
            "workflow_runs": {"complete": False, "scope": "latest_100"},
            "commits": {"complete": False, "scope": "latest_20"},
        },
        "branches": [{"name": "main", "sha": branch_sha, "protected": True}],
        "pull_requests": [{"number": 2, "state": pr_state, "draft": True, "head_sha": "def"}],
        "issues": [{"number": 10, "state": "open", "title": "Test"}],
        "workflow_runs": [{"id": 99, "status": "completed", "conclusion": "success"}],
        "commits": [{"sha": "abc123", "message": "Initial"}],
    }


class GscTests(unittest.TestCase):
    def test_snapshot_hash_ignores_capture_time(self):
        a = normalize_snapshot(fixture("2026-11-30T08:00:00Z"))
        b = normalize_snapshot(fixture("2026-11-30T09:00:00Z"))
        self.assertEqual(a["snapshot_id"], b["snapshot_id"])

    def test_snapshot_hash_changes_when_content_changes(self):
        a = normalize_snapshot(fixture("2026-11-30T08:00:00Z"))
        b = normalize_snapshot(fixture("2026-11-30T09:00:00Z", branch_sha="xyz"))
        self.assertNotEqual(a["snapshot_id"], b["snapshot_id"])

    def test_branch_change_is_detected(self):
        before = fixture("2026-11-30T08:00:00Z")
        after = fixture("2026-11-30T09:00:00Z", branch_sha="newsha")
        result = compare_snapshots(before, after)
        changed = [x for x in result["events"] if x["collection"] == "branches"]
        self.assertEqual(len(changed), 1)
        self.assertEqual(changed[0]["event_type"], "changed")
        self.assertEqual(changed[0]["resource_id"], "main")

    def test_pr_state_change_is_detected(self):
        result = compare_snapshots(
            fixture("2026-11-30T08:00:00Z"),
            fixture("2026-11-30T09:00:00Z", pr_state="closed"),
        )
        event = next(x for x in result["events"] if x["collection"] == "pull_requests")
        self.assertEqual(event["event_type"], "changed")

    def test_new_issue_is_detected(self):
        after = fixture("2026-11-30T09:00:00Z")
        after["issues"].append({"number": 11, "state": "open", "title": "New"})
        result = compare_snapshots(fixture("2026-11-30T08:00:00Z"), after)
        self.assertTrue(any(x["event_type"] == "added" and x["resource_id"] == "11" for x in result["events"]))

    def test_removal_requires_complete_current_collection(self):
        before = fixture("2026-11-30T08:00:00Z")
        after = fixture("2026-11-30T09:00:00Z", coverage_complete=False)
        after["issues"] = []
        result = compare_snapshots(before, after)
        self.assertFalse(any(x["event_type"] == "removed" and x["collection"] == "issues" for x in result["events"]))
        self.assertTrue(any("issues" in warning for warning in result["coverage_warnings"]))

    def test_removal_is_emitted_when_current_collection_is_complete(self):
        before = fixture("2026-11-30T08:00:00Z")
        after = fixture("2026-11-30T09:00:00Z")
        after["issues"] = []
        result = compare_snapshots(before, after)
        self.assertTrue(any(x["event_type"] == "removed" and x["collection"] == "issues" for x in result["events"]))

    def test_cross_repository_comparison_is_rejected(self):
        before = fixture("2026-11-30T08:00:00Z")
        after = fixture("2026-11-30T09:00:00Z")
        after["repository"]["full_name"] = "someone/else"
        with self.assertRaisesRegex(ValueError, "different repositories"):
            compare_snapshots(before, after)

    def test_future_previous_snapshot_order_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cannot predate"):
            compare_snapshots(fixture("2026-11-30T10:00:00Z"), fixture("2026-11-30T09:00:00Z"))

    def test_duplicate_resource_ids_are_rejected(self):
        raw = fixture("2026-11-30T08:00:00Z")
        raw["branches"].append(copy.deepcopy(raw["branches"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate branches identity"):
            normalize_snapshot(raw)

    def test_timezone_is_mandatory(self):
        raw = fixture("2026-11-30T08:00:00Z")
        raw["captured_at"] = "2026-11-30T08:00:00"
        with self.assertRaisesRegex(ValueError, "timezone"):
            normalize_snapshot(raw)

    def test_event_ids_are_deterministic(self):
        before = fixture("2026-11-30T08:00:00Z")
        after = fixture("2026-11-30T09:00:00Z", branch_sha="newsha")
        a = compare_snapshots(before, after)
        b = compare_snapshots(before, after)
        self.assertEqual([x["event_id"] for x in a["events"]], [x["event_id"] for x in b["events"]])


if __name__ == "__main__":
    unittest.main()
