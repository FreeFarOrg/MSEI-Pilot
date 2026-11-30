import json
import tempfile
import unittest
from pathlib import Path

from registry import append_event, load_gsc_artifact_bundle, read_registry, verify_chain


def sample_event(event_id="evt-1"):
    return {
        "event_id": event_id,
        "decision_id": "DOSA-DEC-20261130-0001",
        "report_id": "DOSA-RPT-20261130-0001",
        "proposal_id": "PROP-001",
        "source": {
            "repository": "FreeFarOrg/MSEI-Pilot",
            "workflow_run_id": 46444328504,
            "artifact_id": 15391641313,
            "artifact_digest": "sha256:" + "a" * 64,
            "snapshot_id": "snap-001",
            "alert_id": "alert-001",
        },
        "actor": {"actor_id": "owner-placeholder", "role": "owner"},
        "action": "acknowledge",
        "occurred_at": "2026-11-30T15:00:00Z",
        "reason": "Synthetic test event only",
        "scope": "record acknowledgement only",
        "valid_until": None,
        "supersedes_event_id": None,
    }


class RegistryTests(unittest.TestCase):
    def test_append_and_verify_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            first = append_event(path, sample_event())
            second = append_event(path, sample_event("evt-2"))
            records = read_registry(path)
            self.assertEqual([1, 2], [r["sequence"] for r in records])
            self.assertEqual(first["record_hash"], second["previous_hash"])
            self.assertTrue(verify_chain(records)["valid"])

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            row = json.loads(path.read_text().strip())
            row["reason"] = "altered"
            path.write_text(json.dumps(row) + "\n")
            with self.assertRaisesRegex(ValueError, "record_hash mismatch"):
                read_registry(path)

    def test_duplicate_event_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            with self.assertRaisesRegex(ValueError, "Duplicate event_id"):
                append_event(path, sample_event())

    def test_gsc_import_is_read_only_and_checks_linkage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "owner-report.json").write_text(json.dumps({"repository":"FreeFarOrg/MSEI-Pilot","snapshot_id":"s1"}))
            (root / "event-ledger.json").write_text(json.dumps({"records":[]}))
            (root / "normalized-snapshot.json").write_text(json.dumps({"repository":{"full_name":"FreeFarOrg/MSEI-Pilot"},"snapshot_id":"s1"}))
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            result = load_gsc_artifact_bundle(root, "FreeFarOrg/MSEI-Pilot")
            after = {p.name: p.read_bytes() for p in root.iterdir()}
            self.assertTrue(result["read_only"])
            self.assertEqual(before, after)

    def test_gsc_import_rejects_mismatched_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "owner-report.json").write_text(json.dumps({"repository":"someone/else","snapshot_id":"s1"}))
            (root / "event-ledger.json").write_text("{}")
            (root / "normalized-snapshot.json").write_text(json.dumps({"repository":{"full_name":"someone/else"},"snapshot_id":"s1"}))
            with self.assertRaisesRegex(ValueError, "does not match"):
                load_gsc_artifact_bundle(root, "FreeFarOrg/MSEI-Pilot")


if __name__ == "__main__":
    unittest.main()
