# Contributing to MSEI-Pilot

Thank you for your interest in reviewing and improving MSEI-Pilot. The repository is public, but changes to the canonical branch are controlled.

## Before contributing

1. Read the [Project Charter](docs/00-project-charter.md), [Agent Charter](docs/02-agent-charter.md), and [Security and Governance Baseline](docs/03-security-and-governance.md).
2. Open or comment on an Issue to discuss substantial changes before implementation.
3. Do not submit secrets, private data, confidential employer material, production data, or unlicensed third-party material.
4. Do not assume that public visibility grants permission to reuse the project's code or documentation. The project license and contribution terms have not yet been selected. Until those terms are published, discuss proposed code contributions with the maintainers before investing substantial work.

## Change workflow

1. Create a focused branch from the latest `main`.
2. Make the smallest coherent change.
3. Include tests or reproducible validation for behavior changes.
4. Update documentation when behavior, architecture, security, or setup changes.
5. Open a Pull Request using the repository template.
6. Explain the objective, scope, evidence, tests, risks, and rollback plan.
7. Respond to independent review and maintainer feedback.

## Review and merge

- Do not push directly to `main`.
- A change requires independent review and explicit human maintainer approval.
- Authors must not approve or merge their own Pull Requests.
- Automated checks do not replace human review.
- Maintainers may request changes or close contributions that are out of scope, unsafe, unsupported, or inconsistent with the pilot objectives.

## AI-assisted contributions

Disclose material AI assistance in the Pull Request description. The human submitter remains responsible for verifying originality, licensing, correctness, security, and test claims. AI agents must not claim tests or reviews that were not actually performed.

## Security

Do not disclose vulnerabilities in public Issues or Pull Requests. Follow [SECURITY.md](SECURITY.md).
