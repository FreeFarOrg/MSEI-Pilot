import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class OwnerConsoleContractTests(unittest.TestCase):
    def test_export_schema_is_strict_and_no_execution(self):
        schema = json.loads((ROOT / "schemas/owner-session-export.schema.json").read_text())
        self.assertEqual(schema["properties"]["execution_authority"]["const"], "none")
        self.assertEqual(schema["properties"]["mode"]["const"], "local_demo_only")
        self.assertFalse(schema["properties"]["events"]["items"]["properties"]["execution_authorized"]["const"])

    def test_console_is_rtl_and_discloses_demo_mode(self):
        html = (ROOT / "index.html").read_text()
        self.assertIn('<html lang="fa" dir="rtl">', html)
        self.assertIn("بدون اتصال به GitHub", html)
        self.assertIn("execution_authorized:false", html)
        self.assertIn("local_demo_only", html)

    def test_no_network_submission_or_github_mutation(self):
        html = (ROOT / "index.html").read_text()
        self.assertNotIn("fetch(", html)
        self.assertNotIn("XMLHttpRequest", html)
        self.assertNotIn("api.github.com", html)
        self.assertNotIn("pulls/", html)

if __name__ == "__main__":
    unittest.main()
