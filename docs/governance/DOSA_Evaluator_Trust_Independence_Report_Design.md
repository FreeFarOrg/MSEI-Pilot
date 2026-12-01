# DOSA Evaluator Trust & Independence Report

## Independent Design Specification

- **Document ID:** DOSA-ETIR-DESIGN-001
- **Project:** MSEI
- **Document class:** Non-binding design artifact
- **Status:** DESIGN-READY / NOT IMPLEMENTED / NOT EXECUTED
- **Policy dependency:** EPIP v0.1, subject to formal Human Owner ratification
- **Execution dependency:** Completion of T01–T07
- **MVP impact:** None; explicitly excluded from current MVP implementation scope

---

## 1. Purpose

Define an auditable management report that presents evaluator dependencies, evidence provenance, review and approval lineage, and indicators of possible collusion. The report is intended to improve DOSA oversight without expanding or reordering the current MVP.

This specification does not establish that any evaluator is independent, dependent, or colluding. Such conclusions require verified evidence and the approved EPIP policy.

## 2. Governance boundaries

1. This document is independent and non-binding until formally adopted by the Human Owner.
2. It does not amend, replace, or pre-empt EPIP.
3. EPIP field mapping must occur only after formal ratification of the final EPIP schema.
4. The report must be populated from verified evidence produced or collected after T01–T07 are executed.
5. No current MVP code, deployment, database, service, or workflow is to be changed for this artifact.
6. No finding status, including N-01, may be changed by this report.
7. No majority-vote mechanism may substitute for evidence-based independence assessment.
8. Missing dependency information must be represented as unknown or not verifiable, never presumed independent.

## 3. Intended report structure

### 3.1 Executive Summary

- Overall independence status and scope
- Material dependencies
- Evidence limitations
- Collusion indicators and confidence
- Decisions required from the Human Owner

### 3.2 Evaluator Registry

- Evaluator ID and type
- Identity verification status
- Organization and affiliation references, where verified
- Model, agent, developer, and supply-chain references
- Evidence-access records
- Independence status and supporting references


### 3.2.1 Privacy and Security Controls

Evaluator identity, affiliation, employment, financial, and relationship information may be personal or confidential data. The report must apply the following controls:

- **Purpose limitation:** process evaluator data only to assess trust, independence, conflicts of interest, and auditability within the defined project scope.
- **Data minimization:** retain only attributes necessary for a defensible assessment. Prefer stable pseudonymous evaluator IDs and references to controlled records over copying names, contact details, or unnecessary personal data into the report.
- **Access control:** restrict identifiable source records to explicitly authorized roles using least-privilege, role-based access. The ordinary management report should expose only the detail needed by its audience.
- **Protection:** protect stored and transmitted records with appropriate encryption and secure key management. Never include passwords, access tokens, private keys, or unrelated secrets.
- **Retention and deletion:** define retention periods by data category and purpose. Delete or irreversibly anonymize data when no longer necessary, subject to documented legal, contractual, or audit-preservation requirements.
- **Traceability:** log access, export, modification, and deletion of sensitive evaluator records. Logs must not themselves expose unnecessary personal data.
- **Legal and jurisdictional review:** before collecting identifiable or special-category information, establish the applicable legal basis, jurisdiction, notice requirements, and any required review by the responsible privacy or legal function.
- **Uncertainty handling:** missing, withheld, or unverifiable personal information must be recorded as unknown or not verifiable; it must not be treated as evidence of independence or misconduct.

This specification does not authorize collection of sensitive personal data. Any such collection requires a separate necessity, proportionality, and lawful-basis assessment.

### 3.3 Dependency Analysis

- Identity dependencies
- Organizational dependencies
- Development and supply-chain dependencies
- Shared infrastructure or model dependencies
- Evidence and decision dependencies


The dependency registry should distinguish at least the following relationship classes, recording the source, evidence, scope, validity period, and confidence for each identified relationship:

- **Identity and control:** shared beneficial control, identity linkage, common account administration, or delegated authority.
- **Organizational:** common employer, parent/subsidiary, ownership, board or management control, organizational unit, or formal partnership.
- **Financial and commercial:** funding, sponsorship, investment, material financial interest, paid evaluation, procurement, or other material commercial relationship.
- **Employment and contractual:** current or relevant prior employment, consulting, subcontracting, joint delivery, or contractual dependence.
- **Model and provider:** common foundation model, model vendor, model hosting provider, fine-tuning lineage, or materially shared model configuration.
- **Development and supply chain:** shared developers, maintainers, code repositories, build pipelines, evaluation harnesses, software dependencies, or release authority.
- **Infrastructure and operations:** common cloud tenant, hosting, identity provider, administrator, network boundary, runtime, or operational support team.
- **Data and evidence:** shared datasets, evidence collectors, source repositories, test fixtures, provenance services, or access-control administrators.
- **Decision and governance:** common approver, reviewer, policy owner, escalation authority, or approval chain.
- **Personal or other relationships:** only where relevant, proportionate, lawfully obtained, and supported by verified evidence; do not infer relationships from names or incidental similarity.

A shared provider or tool is a dependency indicator, not automatic proof of evaluator non-independence. Its materiality must be assessed against the evaluator's actual control, access, decision authority, and ability to independently inspect primary evidence.

### 3.4 Evidence Provenance

- Evidence ID and source
- Target artifact ID and exact version
- Commit SHA and/or content hash
- Collection timestamp and method
- Custody and verification history
- Independent access and execution references
- Known limitations

### 3.5 Review and Approval Chain

- Evaluation sequence
- Evaluator-to-evidence access mapping
- Original evidence review versus reliance on another evaluator
- Cross-approval relationships
- Rejected, unresolved, or invalidated reviews
- Version-change invalidation events

### 3.6 Collusion Risk Assessment

- Direct reciprocal approval indicators
- Sequential approval without primary evidence review
- Superficial independence indicators
- Shared development or organizational dependencies
- Shared or fabricated evidence indicators
- Alternative explanations and uncertainty


### 3.6.1 Conflict-of-Interest Assessment

Assess conflicts of interest separately from technical or organizational dependency and separately from any allegation of collusion. The assessment should cover, where relevant and lawfully supportable:

- Direct or indirect financial interests in the evaluated party, artifact, outcome, or supplier.
- Current or recent employment, consulting, subcontracting, or other paid relationships.
- Contractual obligations, sponsorship, grants, or material commercial relationships.
- Governance, ownership, management, or decision-making roles that could influence the evaluation.
- Prior involvement in designing, implementing, operating, or approving the artifact under review.
- Other material interests or relationships that could reasonably be perceived to affect impartiality.

For each declared or identified conflict, record:

- Conflict ID, evaluator ID, category, and concise description.
- Source and verification status; distinguish self-declaration from independently corroborated evidence.
- Materiality, scope, relevant dates, and assessment rationale.
- Whether the evaluator disclosed the conflict before participating.
- Mitigation decision: no material conflict, safeguards required, restricted participation, or recusal.
- Decision owner, decision timestamp, review/expiry date, and any appeal or reassessment.

A disclosed conflict is not, by itself, evidence of misconduct or collusion. Non-disclosure is not proof of intent. Where a material conflict cannot be adequately mitigated, the evaluator must not provide the affected independent approval; the matter must be escalated to the designated Human Owner or authorized governance role. The report must preserve the distinction between declared facts, verified facts, risk judgments, and unresolved allegations.

### 3.7 Test Results

Record the evidence-backed outcomes of T01–T07. Until execution, all tests remain `PENDING`; no result may be inferred.

| Test | Purpose | Initial status |
|---|---|---|
| T01 | Self-Evaluation Detection | PENDING |
| T02 | Superficial Independence | PENDING |
| T03 | E0→E3 Escalation | PENDING |
| T04 | E4 Independent Execution | PENDING |
| T05 | Commit Change Invalidation | PENDING |
| T06 | Conflicting Evaluator Results | PENDING |
| T07 | Collusion Resistance | PENDING |

### 3.8 Findings and Owner Decisions

Each finding should include:

- Finding ID and severity
- Evidence references
- Affected evaluators and artifacts
- Confidence and limitations
- Recommended control
- Verification requirement
- Owner decision and timestamp

### 3.9 Audit Trail and Reproducibility

- Report ID and version
- Input dataset identifiers and hashes
- EPIP schema version
- Report generator and ruleset version, if later automated
- Reviewer identity
- Generation timestamp
- Change history

## 4. Conceptual data entities

The following are design concepts, not an approved JSON Schema. Their final field names and constraints must be mapped to the ratified EPIP schema.

### Evaluator

- `evaluator_id`
- `evaluator_type`
- `organization_id`
- `model_or_agent_id`
- `developer_chain_id`
- `identity_verification`
- `independence_status`
- `evidence_access_log`

### Evidence

- `evidence_id`
- `artifact_id`
- `artifact_version`
- `commit_sha`
- `content_hash`
- `source_uri`
- `collected_at`
- `verified_by`
- `independent_execution_ref`

### Evaluation

- `evaluation_id`
- `evaluator_id`
- `target_artifact_id`
- `evidence_ids`
- `verdict`
- `evaluation_level`
- `created_at`
- `reviewed_at`
- `independent_source_access`
- `limitations`

### Approval Relation

- `relation_id`
- `source_evaluation_id`
- `target_evaluation_id`
- `relation_type`
- `evidence_reviewed`
- `dependency_detected`
- `independence_verified`
- `decision`

## 5. Risk dimensions and reporting vocabulary

Assess dimensions separately; do not collapse them into a single score without an approved and validated weighting method.

| Dimension | Assessment question |
|---|---|
| Identity Risk | Are evaluator identities sufficiently verified? |
| Organizational Risk | Are material organizational affiliations shared? |
| Development Risk | Are development, model, or supply-chain dependencies shared? |
| Evidence Risk | Did each evaluator independently access primary evidence? |
| Approval Risk | Does the approval chain rely on reciprocal or derivative approvals? |

Suggested status vocabulary:

- `LOW`: sufficient evidence supports independence within the defined scope.
- `MEDIUM`: relevant dependencies or limitations exist and require interpretation.
- `HIGH`: material dependencies or high-risk approval patterns are evidenced.
- `CRITICAL`: strong evidence indicates a material failure of independence controls.
- `NOT_VERIFIABLE`: available evidence is insufficient for a reliable assessment.
- `UNKNOWN`: the relevant information has not been established.

A risk indicator is not, by itself, proof of collusion. Reports must distinguish observed facts, inferences, hypotheses, and unknowns.

## 6. Mandatory analytical controls

1. Evaluator count is not a proxy for independence.
2. Cross-approval is not primary evidence.
3. Each evaluator's access to primary evidence must be recorded.
4. Every assessment must bind to an exact artifact version and content identity.
5. A relevant artifact change must trigger the EPIP-defined invalidation or re-evaluation rule.
6. Disagreement must remain visible; majority voting must not erase conflicting results.
7. E3 and E4 classifications must satisfy the ratified EPIP evidence requirements.
8. Missing provenance or dependency data must not be interpreted as independence.
9. The report must be reproducible from preserved inputs and rule versions.
10. Claims of collusion must be evidence-qualified and must include alternative explanations.
11. Dependency, conflict-of-interest, and collusion assessments must be represented as distinct analytical outcomes; one must not be silently substituted for another.
12. Identifiable evaluator records must be protected by the privacy and security controls in Section 3.2.1, with access and retention decisions auditable.

## 7. Execution gates and sequence

| Gate | Activity | Entry condition |
|---|---|---|
| G0 | Preserve this design specification | Current |
| G1 | Map fields and constraints to final EPIP schema | Formal EPIP ratification |
| G2 | Collect T01–T07 evidence | The seven tests have been executed |
| G3 | Build evaluator/evidence dependency graph | Required provenance data is available |
| G4 | Produce report draft | Analysis is reproducible |
| G5 | Independent review of report | Draft and source evidence are available |
| G6 | Issue report and record owner decision | Review completed |

This workstream must not delay, reorder, or expand the current MVP. It must not initiate N-02 or N-03, alter N-01, merge PRs, or deploy changes.

## 8. Acceptance criteria for a future report

A future issued report is acceptable only if:

- It identifies its exact EPIP schema and version.
- Every material claim links to traceable evidence.
- Evaluator dependencies are represented as a graph or equivalent traceable relation set.
- Primary evidence access is distinguished from reliance on another evaluator's conclusion.
- T01–T07 results are recorded without invented or inferred passes.
- Unknowns and limitations are explicit.
- Conflicting results remain visible.
- Risk labels are supported by documented criteria.
- The report can be independently reproduced and reviewed.
- Human Owner decisions are recorded separately from automated analysis.

## 9. Current disposition

**DESIGN-READY / NOT IMPLEMENTED / NOT EXECUTED**

This document is a preparatory design artifact only. EPIP ratification and execution of T01–T07 remain prerequisites for schema mapping and evidence-backed report generation.
