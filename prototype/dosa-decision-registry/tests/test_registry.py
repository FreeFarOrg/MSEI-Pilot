import json
import tempfile
import unittest
from pathlib import Path

from registry import append_event, load_gsc_artifact_bundle, read_registry, verify_chain


REPOSITORY = "FreeFarOrg/MSEI-Pilot"
GENESIS_HASH = "0" * 64


def sample_event(event_id="evt-1"):
    return {
        "event_id": event_id,
        "decision_id": "DOSA-DEC-20261130-0001",
        "report_id": "DOSA-RPT-20261130-0001",
        "proposal_id": "PROP-001",
        "source": {"repository": REPOSITORY, "ref": "fixture:synthetic"},
        "actor": {"actor_id": "owner-placeholder", "role": "owner"},
        "action": "acknowledge",
        "occurred_at": "2026-11-30T15:00:00Z",
        "reason": "Synthetic test event only",
        "scope": {"resource": "fixture", "effect": "acknowledgement-only"},
        "valid_until": None,
        "supersedes_event_id": None,
    }


def write_gsc_bundle(root: Path, repository=REPOSITORY):
    files = {
        "owner-report.json": {"repository": repository, "snapshot_id": "s1"},
        "event-ledger.json": {
            "repository": repository, "schema_version": "0.2.0",
            "records": [], "head_hash": GENESIS_HASH
        },
        "change-events.json": {
            "repository": repository, "current_snapshot_id": "s1",
            "event_count": 0, "events": []
        },
        "normalized-snapshot.json": {
            "repository": {"full_name": repository}, "snapshot_id": "s1",
            "branches": [], "pull_requests": []
        },
        "snapshot.json": {
            "repository": {"full_name": repository},
            "branches": [], "pull_requests": []
        },
    }
    for name, value in files.items():
        (root / name).write_text(json.dumps(value), encoding="utf-8")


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
            self.assertEqual(2, len(path.read_text(encoding="utf-8").splitlines()))

    def test_system_managed_fields_cannot_be_injected(self):
        reserved = {
            "registry_version": "99.99.99",
            "sequence": 999,
            "previous_hash": "f" * 64,
            "record_hash": "e" * 64,
        }
        for field, value in reserved.items():
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "events.jsonl"
                    event = sample_event()
                    event[field] = value
                    with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                        append_event(path, event)
                    self.assertFalse(path.exists())

    def test_null_system_managed_fields_cannot_be_injected(self):
        for field in ("registry_version", "sequence", "previous_hash", "record_hash"):
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "events.jsonl"
                    event = sample_event()
                    event[field] = None
                    with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                        append_event(path, event)
                    self.assertFalse(path.exists())

    def test_valid_event_metadata_is_generated_by_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            row = append_event(path, sample_event())
            self.assertEqual("0.2.0", row["registry_version"])
            self.assertEqual(1, row["sequence"])
            self.assertEqual(GENESIS_HASH, row["previous_hash"])
            self.assertEqual(row["record_hash"], json.loads(path.read_text(encoding="utf-8"))["record_hash"])

    def test_n01_red_green_against_pre_fix_implementation(self):
        import importlib.util
        import subprocess

        baseline_commit = "a7f935a9e6135ae77483c85e2e53e23448b87789"
        baseline_path = "prototype/dosa-decision-registry/registry.py"
        baseline_source = subprocess.run(
            ["git", "show", f"{baseline_commit}:{baseline_path}"],
            check=True, capture_output=True, text=True,
        ).stdout

        with tempfile.TemporaryDirectory() as tmp:
            module_path = Path(tmp) / "baseline_registry.py"
            module_path.write_text(baseline_source, encoding="utf-8")
            spec = importlib.util.spec_from_file_location("baseline_registry", module_path)
            baseline = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(baseline)

            vulnerable_path = Path(tmp) / "baseline-events.jsonl"
            injected = sample_event("baseline-injected")
            injected["sequence"] = 999
            baseline.append_event(vulnerable_path, injected)
            baseline_row = json.loads(vulnerable_path.read_text(encoding="utf-8"))
            self.assertEqual(999, baseline_row["sequence"])

            fixed_path = Path(tmp) / "fixed-events.jsonl"
            fixed_event = sample_event("fixed-injected")
            fixed_event["sequence"] = 999
            with self.assertRaisesRegex(ValueError, "Reserved system-managed"):
                append_event(fixed_path, fixed_event)
            self.assertFalse(fixed_path.exists())

    def test_n01_t08_post_append_returned_object_mutation_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            returned = append_event(path, sample_event())
            persisted_before = path.read_bytes()
            original_hash = returned["record_hash"]

            # append_event persists the JSONL record before returning this object.
            # N01-T08 therefore tests caller mutation after append has completed.
            returned["sequence"] = 999
            returned["registry_version"] = "99.99.99"
            returned["previous_hash"] = "f" * 64
            returned["record_hash"] = "e" * 64
            returned["reason"] = "mutated after append"
            returned["source"]["ref"] = "mutated-after-append"
            returned["actor"]["role"] = "forged-after-append"
            returned["scope"]["effect"] = "mutated-after-append"

            self.assertEqual(persisted_before, path.read_bytes())
            persisted = read_registry(path)
            self.assertEqual(1, persisted[0]["sequence"])
            self.assertEqual("0.2.0", persisted[0]["registry_version"])
            self.assertEqual(GENESIS_HASH, persisted[0]["previous_hash"])
            self.assertEqual(original_hash, persisted[0]["record_hash"])
            self.assertEqual("fixture:synthetic", persisted[0]["source"]["ref"])
            self.assertEqual("owner", persisted[0]["actor"]["role"])
            self.assertEqual("acknowledgement-only", persisted[0]["scope"]["effect"])
            self.assertTrue(verify_chain(persisted)["valid"])

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            row = json.loads(path.read_text(encoding="utf-8").strip())
            row["reason"] = "altered"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record_hash mismatch"):
                read_registry(path)

    def test_duplicate_event_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            append_event(path, sample_event())
            with self.assertRaisesRegex(ValueError, "Duplicate event_id"):
                append_event(path, sample_event())

    def test_malformed_action_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            event = sample_event()
            event["action"] = ["approve"]
            with self.assertRaisesRegex(ValueError, "Unsupported registry action"):
                append_event(path, event)

    def test_empty_registry_is_valid_empty_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            self.assertEqual([], read_registry(path))

    def test_gsc_import_is_read_only_and_checks_linkage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_gsc_bundle(root)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            result = load_gsc_artifact_bundle(root, REPOSITORY)
            after = {p.name: p.read_bytes() for p in root.iterdir()}
            self.assertTrue(result["read_only"])
            self.assertEqual("s1", result["snapshot_id"])
            self.assertEqual(before, after)

    def test_gsc_import_rejects_mismatched_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_gsc_bundle(root, "someone/else")
            with self.assertRaisesRegex(ValueError, "repository mismatch"):
                load_gsc_artifact_bundle(root, REPOSITORY)


if __name__ == "__main__":
    unittest.main()
