import unittest
from evidence_firewall import inspect_evidence


class EvidenceFirewallTests(unittest.TestCase):
    def test_integrity_is_derived_not_trusted_from_input(self):
        item = {
            "evidence_id": "EVD-AGENT-1", "source_type": "agent_claim",
            "source_uri": "agent://builder/task-1", "agent_id": "builder-1",
            "observed_at": "2026-11-30T08:00:00Z",
            "claim_supported": "I completed the task",
            "integrity": "human_confirmed",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["accepted"][0]["integrity"], "unverified_claim")
        self.assertEqual(result["accepted"][0]["trust_derived_by"], "DOSA_EVIDENCE_FIREWALL")

    def test_synthetic_evidence_never_becomes_independently_verified(self):
        item = {
            "evidence_id": "EVD-SYN-1", "source_type": "synthetic_ci",
            "source_uri": "fixture://ci/1", "observed_at": "2026-11-30T08:00:00Z",
            "claim_supported": "CI passed", "integrity": "test_observed",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["accepted"][0]["integrity"], "synthetic_fixture")

    def test_github_evidence_requires_retrieval_provenance(self):
        item = {
            "evidence_id": "EVD-GH-PR-1", "source_type": "github_pull_request",
            "source_uri": "https://github.com/acme/demo/pull/1",
            "source_id": "pull/1", "observed_at": "2026-11-30T08:00:00Z",
            "claim_supported": "PR is open",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["quarantined"][0]["reason"], "github_provenance_incomplete")
        self.assertEqual(result["accepted"], [])

    def test_github_evidence_with_complete_provenance_is_source_observed(self):
        item = {
            "evidence_id": "EVD-GH-PR-1", "source_type": "github_pull_request",
            "source_uri": "https://github.com/acme/demo/pull/1",
            "source_id": "pull/1", "observed_at": "2026-11-30T08:00:00Z",
            "retrieved_at": "2026-11-30T08:05:00Z", "claim_supported": "PR is open",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["accepted"][0]["integrity"], "source_observed")
        self.assertEqual(result["status"], "pass")

    def test_future_or_impossible_timeline_is_quarantined(self):
        item = {
            "evidence_id": "EVD-AGENT-2", "source_type": "agent_claim",
            "source_uri": "agent://builder/task-1", "agent_id": "builder-1",
            "observed_at": "2026-11-30T10:00:00Z",
            "claim_supported": "Claim from the future",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["quarantined"][0]["reason"], "impossible_evidence_timeline")

    def test_unknown_source_is_quarantined(self):
        item = {
            "evidence_id": "EVD-UNKNOWN-1", "source_type": "unrecognized",
            "source_uri": "https://example.com", "observed_at": "2026-11-30T08:00:00Z",
            "claim_supported": "Unknown source",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertEqual(result["quarantined"][0]["reason"], "unknown_source_type")

    def test_stale_source_observation_is_flagged(self):
        item = {
            "evidence_id": "EVD-STALE-1", "source_type": "github_issue",
            "source_uri": "https://github.com/acme/demo/issues/1",
            "source_id": "issue/1", "observed_at": "2026-11-01T08:00:00Z",
            "retrieved_at": "2026-11-30T08:00:00Z", "claim_supported": "Issue is open",
        }
        result = inspect_evidence([item], "2026-11-30T09:00:00Z")
        self.assertTrue(result["accepted"][0]["is_stale"])
        self.assertEqual(result["stale_evidence_ids"], ["EVD-STALE-1"])
        self.assertEqual(result["status"], "warning")

    def test_duplicate_evidence_ids_are_rejected(self):
        item = {
            "evidence_id": "EVD-AGENT-3", "source_type": "agent_claim",
            "source_uri": "agent://builder/task-1", "agent_id": "builder-1",
            "observed_at": "2026-11-30T08:00:00Z", "claim_supported": "Claim",
        }
        with self.assertRaisesRegex(ValueError, "Duplicate evidence_id"):
            inspect_evidence([item, dict(item)], "2026-11-30T09:00:00Z")


if __name__ == "__main__":
    unittest.main()
