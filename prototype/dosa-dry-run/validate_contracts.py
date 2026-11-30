#!/usr/bin/env python3
"""Validate DOSA report and owner-event JSON contracts in CI."""
import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).parent
SCHEMAS = ROOT / "schemas"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    report_schema = load(SCHEMAS / "report.schema.json")
    event_schema = load(SCHEMAS / "owner-decision-event.schema.json")
    Draft202012Validator.check_schema(report_schema)
    Draft202012Validator.check_schema(event_schema)

    checker = FormatChecker()
    Draft202012Validator(report_schema, format_checker=checker).validate(load(args.report))

    event_validator = Draft202012Validator(event_schema, format_checker=checker)
    valid_event = {
        "event_id": "EV-CI-VALID-1",
        "decision_id": "DEC-CI-1",
        "actor": "owner",
        "action": "defer",
        "occurred_at": "2026-11-30T10:00:00Z",
        "new_response_due_at": "2026-12-01T10:00:00Z"
    }
    event_validator.validate(valid_event)

    invalid_system_approval = dict(valid_event, actor="system", action="approve")
    if event_validator.is_valid(invalid_system_approval):
        raise SystemExit("Contract error: system actor must not approve decisions.")

    invalid_owner_expiry = dict(valid_event, action="expire")
    if event_validator.is_valid(invalid_owner_expiry):
        raise SystemExit("Contract error: only system may expire decisions.")

    print("JSON contracts: PASS (report, owner event, negative authorization cases)")


if __name__ == "__main__":
    main()
