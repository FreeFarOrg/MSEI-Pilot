import json
import unittest
from pathlib import Path

from glossary_views import DATA, sorted_entries


class GlossaryTests(unittest.TestCase):
    def test_ids_are_unique(self):
        ids = [entry["id"] for entry in DATA["entries"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_acronyms_are_unique_when_present(self):
        acronyms = [entry["acronym"] for entry in DATA["entries"] if entry["acronym"]]
        self.assertEqual(len(acronyms), len(set(acronyms)))

    def test_every_entry_has_persian_definition_and_category(self):
        for entry in DATA["entries"]:
            self.assertTrue(entry["term_fa"].strip())
            self.assertTrue(entry["definition_fa"].strip())
            self.assertTrue(entry["category"].strip())

    def test_all_supported_sort_methods_return_all_entries(self):
        count = len(DATA["entries"])
        for method in ("acronym", "english_term", "persian_term", "category", "workflow_stage"):
            self.assertEqual(len(sorted_entries(method)), count)

    def test_persian_and_english_sort_are_deterministic(self):
        for method in ("persian_term", "english_term"):
            first = [x["id"] for x in sorted_entries(method)]
            second = [x["id"] for x in sorted_entries(method)]
            self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
