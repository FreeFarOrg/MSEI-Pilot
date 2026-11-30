"""Produce deterministic glossary views sorted by common discovery methods."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "glossary.json").read_text(encoding="utf-8"))
KEYS = {
    "acronym": lambda x: (not bool(x["acronym"]), x["acronym"].casefold(), x["term_en"].casefold()),
    "english_term": lambda x: x["term_en"].casefold(),
    "persian_term": lambda x: x["term_fa"],
    "category": lambda x: (x["category"], x["term_en"].casefold()),
    "workflow_stage": lambda x: (x["workflow_stage"], x["term_en"].casefold()),
}


def sorted_entries(method):
    if method not in KEYS:
        raise ValueError(f"Unknown sort method: {method}")
    return sorted(DATA["entries"], key=KEYS[method])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sort", choices=sorted(KEYS), default="category")
    args = parser.parse_args()
    print(json.dumps({
        "glossary_version": DATA["glossary_version"],
        "sort_method": args.sort,
        "entries": sorted_entries(args.sort),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
