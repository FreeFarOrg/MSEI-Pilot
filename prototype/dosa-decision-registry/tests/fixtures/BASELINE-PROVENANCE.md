# N-01 differential-test baseline fixture provenance

- Source repository: `FreeFarOrg/MSEI-Pilot`
- Original source path: `prototype/dosa-decision-registry/registry.py`
- Original source commit: `a7f935a9e6135ae77483c85e2e53e23448b87789`
- Original Git blob SHA: `ee848f405b702b08bbcb99c1cdf72bf8f49b44f7`
- Vendored fixture path: `tests/fixtures/registry_pre_fix.py`
- Fixture is a byte-for-byte copy of the original source file at the stated commit. The test suite loads this fixture directly; it no longer requires a Git repository or historical object database.
- Differential assertion remains scoped to the demonstrated `sequence=999` injection: baseline persists the injected value; fixed implementation rejects it. This does not claim that all four reserved keys were exploitable in the baseline.
