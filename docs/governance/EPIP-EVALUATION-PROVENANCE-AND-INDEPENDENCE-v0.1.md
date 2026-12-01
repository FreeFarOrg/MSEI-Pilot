# MSEI Evaluation Provenance and Independence Policy (EPIP) v0.1

**Status:** Proposed for Human Owner review; not yet ratified  
**Policy ID:** MSEI-EPIP-001  
**Applies to:** Developer, Test, Reviewer, DOSA, Independent Verifier, and external audit workflows  
**Implementation scope:** MVP governance contract; enforcement may be staged, but provenance fields and truthful status reporting are mandatory wherever an evaluation is recorded.

## 1. Purpose

EPIP prevents an analysis, consensus, CI result, or access-limited auditor opinion from being represented as stronger assurance than the underlying work supports. Every evaluation must preserve its provenance, scope, evidence, limitations, and independence characteristics.

## 2. Governing principles

1. **Provenance before authority:** no evaluation may be used as an approval gate unless its evaluator, method, scope, evidence, timestamp, verdict, and limitations are recorded.
2. **No self-certification:** a developer or agent must not classify its own implementation assessment as independent verification.
3. **Model plurality is not independence:** different model names, vendors, prompts, or personas do not alone establish operational independence.
4. **Exact subject binding:** source-code evaluations must identify the exact commit SHA; document evaluations must identify immutable document/version references or content digests where available.
5. **Evidence transparency:** distinguish evidence directly inspected, evidence merely reported by another party, and evidence independently executed.
6. **Limitations are first-class:** unavailable source, tests, runtime, logs, identity assurance, or permissions must be explicitly recorded.
7. **No verdict laundering:** `NOT_VERIFIABLE`, `DEFERRED`, or partial results must not be transformed into `PASS` by summarization, consensus, or managerial wording.
8. **Human authority remains separate:** an evaluation verdict does not itself authorize merge, deployment, privilege elevation, policy change, or closure where a human decision is required.

## 3. Evaluation classes

| Code | Class | Minimum characteristics | What it can support |
|---|---|---|---|
| E0 | Document-only / access-limited review | Reviewer inspects only a narrative, summary, or incomplete evidence pack; cannot inspect the actual subject or reproduce the claimed result | Review of the supplied narrative and its limitations only; not technical verification |
| E1 | Single-evaluator analysis | One evaluator performs analysis against stated inputs; may be internal to the delivery chain | Internal analysis and issue discovery; not independent assurance |
| E2 | Multi-evaluator assessment | Two or more evaluators have distinct assigned tasks and separately attributable outputs | Cross-perspective challenge; independence is only partial unless access, execution, and decision boundaries are also separated |
| E3 | Independent evidence review | Reviewer is outside the implementation decision chain, can inspect the exact subject and supporting evidence, and records an attributable conclusion | Independent review of the inspected scope; does not imply independent execution |
| E4 | Independent execution audit | E3 conditions plus the auditor independently obtains the exact artifact, executes the prescribed tests/checks in a separately controlled environment, and records raw results | Independent execution assurance for the exact artifact and checks performed |

The class is a description of what actually happened, not the desired class or the evaluator's job title. E0 is not a failed audit; it is a deliberately limited documentary review.

## 4. Independence dimensions

Record each dimension separately:

- **Identity separation:** evaluator is distinct from the implementation author/agent.
- **Development-chain separation:** evaluator did not create, direct, or approve the implementation being assessed.
- **Evidence-access independence:** evaluator obtained and inspected the exact primary evidence rather than relying solely on developer assertions.
- **Execution independence:** evaluator ran the relevant checks in an environment they controlled; otherwise record false.
- **Decision independence:** evaluator could report a negative or inconclusive result without being required to agree with the developer.

Do not calculate a single independence score that hides a failed dimension. A review may be described as independent only when identity, development-chain, evidence-access, and decision separation are supported. An E4 claim additionally requires independent execution.

## 5. Verdict vocabulary

- `PASS`: every criterion within the declared scope is supported by sufficient evidence.
- `FAIL`: one or more in-scope criteria demonstrably fail.
- `NOT_VERIFIABLE`: the evaluator lacks access, evidence, or execution capability required to decide.
- `DEFERRED`: the evaluation is intentionally postponed under an approved staged-maturity policy; record rationale, risk, permitted operating mode, owner, and review trigger.
- `PARTIAL_PASS`: only explicitly listed criteria passed; all remaining criteria and limitations must be identified.

A missing or inaccessible artifact is not automatically a technical failure. It is also not a pass.

## 6. Required Evaluation Record

Every evaluation record must conform to `schemas/evaluation-record.schema.json`. At minimum it records:

- unique evaluation ID and subject ID;
- evaluator ID/type and relationship to the development chain;
- evaluation class (E0–E4) and method;
- exact commit or artifact version where applicable;
- evidence items and whether each was directly inspected, reported, or independently executed;
- all five independence dimensions;
- verdict, criteria assessed, findings, and limitations;
- evaluation timestamp and optional supersession link.

Evaluator identity must be attributable within the available assurance model. Do not invent a person's name, organization, credential, or cryptographic identity. If the identity is unknown, record that fact.

## 7. DOSA enforcement and reporting rules

DOSA must:
1. reject or flag evaluation records missing required provenance fields;
2. prevent E0/E1 results from satisfying an E3/E4 gate;
3. prevent E2 from being labelled independent solely because multiple agents participated;
4. require exact artifact binding for code verification;
5. show verdict and limitations without blending conflicting results into an unqualified consensus;
6. invalidate or mark stale an evaluation when its subject commit changes;
7. keep evaluation verdict separate from owner authorization and finding lifecycle state.

For MVP, these rules may be implemented as deterministic validation and report-generation checks. A separate EAM agent is not required.

## 8. N-01 application

The current N-01 record remains `FIX_IMPLEMENTED_UNVERIFIED`.

- Developer-side CI evidence reports 12 tests passing and schema validation on exact source/test commit `de79b419fd18365f571b0590b9bab9b219390780`. This is implementation/CI evidence, not an E3 or E4 audit.
- The external auditor response available to the project is `NOT_VERIFIABLE`: the auditor reported it could not retrieve or inspect the repository source, complete tests, Git history, or executable CI evidence. It therefore cannot be represented as E3 or E4.
- The auditor's review of the supplied narrative/evidence description is classified E0 (document-only/access-limited review). Its conclusion is valid only for the material actually supplied.
- Required next step for E3: provide the auditor the exact source/test artifact, full tests, schema/data fixture, and CI evidence in a retrievable form; the auditor must inspect the exact subject and record the commit.
- Required next step for E4: in addition to E3, the auditor must independently execute the test and schema-validation commands and preserve attributable raw output.
- Until then, retain `FIX_IMPLEMENTED_UNVERIFIED`. Do not merge, deploy, close N-01, or infer production readiness from the CI result.

## 9. Exceptions and deferred assurance

An assurance activity may be deferred only if the deferral record states: control ID, rationale, risk/severity, affected scope, permitted operating mode, accountable owner, compensating controls, expiry/review date or trigger, and evidence needed to reactivate it. Deferral cannot waive core integrity controls required for the activity being performed.

## 10. Versioning and ratification

This document is a proposed policy. It becomes effective only after explicit Human Owner ratification recorded as a governance event with policy ID, version, exact commit/blob reference, timestamp, and scope. Ratification does not authorize PR merge or production deployment. Amendments create a new version; do not silently rewrite a ratified policy version.
