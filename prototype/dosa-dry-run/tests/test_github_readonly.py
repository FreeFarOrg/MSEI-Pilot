import unittest
from github_readonly import normalize_github_payload, validate_read_only_request


class GitHubReadOnlyTests(unittest.TestCase):
    def test_write_methods_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "only GET"):
            validate_read_only_request("POST", "https://api.github.com/repos/acme/demo/pulls")

    def test_unapproved_api_resources_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "allowlist"):
            validate_read_only_request("GET", "https://api.github.com/user")

    def test_prefix_lookalike_endpoint_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "allowlist"):
            validate_read_only_request("GET", "https://api.github.com/repos/acme/demo/pulls-evil")

    def test_approved_read_endpoint_is_accepted(self):
        validate_read_only_request("GET", "https://api.github.com/repos/acme/demo/pulls/2")

    def test_pull_request_payload_becomes_source_observed_evidence(self):
        payload = {
            "number": 2, "html_url": "https://github.com/acme/demo/pull/2",
            "updated_at": "2026-11-30T08:00:00Z", "state": "open", "draft": True,
            "merged": False, "head": {"sha": "abc123"}, "base": {"ref": "main"},
        }
        result = normalize_github_payload("pull_request", payload, "2026-11-30T08:05:00Z")
        self.assertEqual(result["source_type"], "github_pull_request")
        self.assertEqual(result["source_revision"], "abc123")
        self.assertEqual(result["source_id"], "pull/2")

    def test_workflow_run_preserves_status_and_conclusion(self):
        payload = {
            "id": 77, "html_url": "https://github.com/acme/demo/actions/runs/77",
            "updated_at": "2026-11-30T08:00:00Z", "status": "completed",
            "conclusion": "success", "head_sha": "def456", "event": "pull_request",
        }
        result = normalize_github_payload("workflow_run", payload, "2026-11-30T08:05:00Z")
        self.assertEqual(result["excerpt_or_value"]["conclusion"], "success")
        self.assertEqual(result["source_revision"], "def456")

    def test_payload_from_non_github_host_is_rejected(self):
        payload = {
            "number": 2, "html_url": "https://evil.example/pull/2",
            "updated_at": "2026-11-30T08:00:00Z",
        }
        with self.assertRaisesRegex(ValueError, "canonical HTTPS GitHub"):
            normalize_github_payload("pull_request", payload, "2026-11-30T08:05:00Z")


if __name__ == "__main__":
    unittest.main()
