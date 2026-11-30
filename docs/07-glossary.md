# MSEI — Controlled Glossary and Acronym Register

**Status:** Initial controlled vocabulary  
**Version:** 0.1.0  
**Language policy:** English canonical term; Persian explanation; acronym retained where useful.

## 1. Purpose and rules

This glossary is the canonical terminology register for MSEI-Pilot. It is designed to prevent acronym proliferation, ambiguous naming, inconsistent interface labels, and drift between documentation and implementation.

Rules:

1. Each concept has one **preferred term** and, where useful, one preferred abbreviation.
2. Do not create an acronym merely to shorten a phrase. Use it only when the term recurs and the abbreviation improves clarity.
3. Define an acronym at first use in every major document or user-facing surface.
4. Do not reuse one acronym for multiple concepts.
5. Mark proposed terms as **Proposed** until the owner accepts them.
6. Mark deprecated terms as **Deprecated** and provide the replacement.
7. Keep product names, role names, protocol names, states, and metrics in separate categories.
8. Search this register before introducing a new term. Update this file in the same Pull Request that introduces the term.
9. User-facing Persian labels should explain the meaning, not merely transliterate the English phrase.
10. Prefer plain language in owner reports; expose technical abbreviations only when they add decision value.

## 2. Core project terms

| Preferred term | Abbreviation | Persian meaning | Definition / usage | Status |
|---|---|---|---|---|
| Multi-Agent Systems Engineering Initiative | MSEI | ابتکار مهندسی سامانه‌های چندعاملی | Project and engineering initiative name | Canonical |
| MSEI-Pilot | — | محیط آزمایشی MSEI | Public controlled repository and pilot | Canonical |
| Human Owner | HO | مالک انسانی | Person retaining final authority over project decisions | Canonical |
| Orchestrator | ORCH | هماهنگ‌ساز | Routes work and enforces workflow and policy gates | Canonical |
| Policy Gate | PG | دروازه سیاست | Checks whether a proposed transition/action is permitted | Canonical |
| Control Plane | CP | صفحه کنترل | Coordination, policy, identity, state, and audit functions | Canonical |
| Execution Plane | EP | صفحه اجرا | Isolated environment where bounded tasks and tools run | Canonical |
| Audit Trail | AT | ردپای ممیزی | Append-oriented record of events, evidence, and decisions | Canonical |
| Human Approval Gate | HAG | دروازه تأیید انسانی | Explicit human checkpoint before a controlled action | Canonical |
| Least Privilege | LP | حداقل سطح دسترسی | Grant only permissions required for the assigned role | Canonical |
| Separation of Duties | SoD | تفکیک وظایف | Separate creation, review, verification, and approval responsibilities | Canonical |

## 3. Agent roles and abbreviations

| Preferred term | Abbreviation | Persian meaning | Responsibility | Status |
|---|---|---|---|---|
| Planner Agent | PLA | عامل برنامه‌ریز | Decomposes tasks and defines acceptance criteria | Canonical |
| Researcher Agent | RES | عامل پژوهشگر | Collects and evaluates evidence | Canonical |
| Builder Agent | BLD | عامل سازنده | Produces code or other deliverables | Canonical |
| Independent Reviewer | IR | بازبین مستقل | Challenges deliverables in a separate context | Canonical |
| Safety/Policy Reviewer | SPR | بازبین ایمنی و سیاست | Checks permissions, data handling, and policy compliance | Canonical |
| Verifier Agent | VER | عامل راستی‌آزما | Executes or inspects tests and verifies claims | Canonical |
| Development Operations Supervisor Agent | DOSA | عامل ناظر عملیات توسعه | Observes development operations and reports to the owner | Canonical |
| Human Owner/Approver | HOA | مالک/تأییدکننده انسانی | Makes binding project decisions and approvals | Canonical |

**Naming note:** Use **DOSA** consistently. Do not alternate between “Development Supervisor”, “DevOps Agent”, “Project Manager Agent”, or “PMO Agent” for the same role. DOSA is a project-operations oversight role, not a replacement for a human engineering manager or a conventional DevOps platform.

## 4. DOSA reporting and governance terms

| Preferred term | Abbreviation | Persian meaning | Definition | Status |
|---|---|---|---|---|
| Management Report | MR | گزارش مدیریتی | Concise evidence-linked summary for the owner | Canonical |
| Decision Card | DC | کارت تصمیم | Bounded request requiring an explicit owner response | Canonical |
| Decision ID | DID | شناسه تصمیم | Immutable unique identifier for a decision request | Canonical |
| Evidence Record | ER | رکورد شواهد | Structured pointer to the source supporting a claim | Canonical |
| Data Freshness | DF | تازگی داده | How recently a source was successfully observed | Canonical |
| Data Quality | DQ | کیفیت داده | Completeness, freshness, consistency, and availability | Canonical |
| Owner Response | ORESP | پاسخ مالک | Explicit response to a decision card | Canonical |
| Acknowledgement | ACK | اعلام دریافت | Confirms receipt only; never grants permission | Canonical |
| Scope-Bound Approval | SBA | تأیید محدود به دامنه | Approval valid only for the stated scope and expiry | Canonical |
| Escalation | ESC | ارجاع مدیریتی | Routing a matter to a higher or designated human authority | Canonical |
| Read-Only | RO | فقط‌خواندنی | Permission to inspect without modifying source systems | Canonical |
| Telemetry | — | داده‌های پایش عملیاتی | Events and measurements emitted by tools and workflows | Canonical |

## 5. Workflow, delivery, and quality terms

| Preferred term | Abbreviation | Persian meaning | Definition | Status |
|---|---|---|---|---|
| Pull Request | PR | درخواست ادغام تغییرات | Proposed change reviewed before merging | Canonical |
| Continuous Integration | CI | یکپارچه‌سازی پیوسته | Automated build/test checks for proposed changes | Canonical |
| Continuous Delivery | CD | تحویل پیوسته | Practice of keeping software ready for controlled release | Canonical |
| Acceptance Criteria | AC | معیارهای پذیرش | Observable conditions required for task completion | Canonical |
| Definition of Done | DoD | تعریف تکمیل | Agreed checklist for considering work complete | Canonical |
| Service-Level Objective | SLO | هدف سطح خدمت | Target for a measurable service reliability indicator | Canonical |
| Mean Time to Detect | MTTD | میانگین زمان کشف | Average time between issue occurrence and detection | Canonical |
| Mean Time to Resolve | MTTR | میانگین زمان رفع | Average time to resolve an issue; define exact start/end in each metric | Canonical |
| Benchmark | — | آزمون معیار | Repeatable comparison under controlled conditions | Canonical |
| Dry Run | — | اجرای آزمایشی بدون اثر اجرایی | Simulation or rehearsal that does not change external state | Canonical |
| False Positive | FP | هشدار مثبت کاذب | Alert/finding raised when the condition is absent | Canonical |
| False Negative | FN | منفی کاذب | Failure to detect a condition that is present | Canonical |
| Root Cause Analysis | RCA | تحلیل علت ریشه‌ای | Structured investigation of underlying causes | Canonical |

## 6. States and severity labels

| Label | Persian meaning | Use |
|---|---|---|
| `on_track` | مطابق برنامه | Evidence supports expected progress |
| `attention` | نیازمند توجه | Owner/team attention may be needed |
| `blocked` | متوقف/مسدود | A blocker prevents progress |
| `at_risk` | در معرض خطر | A credible risk threatens an outcome |
| `completed_unverified` | تکمیل اعلام‌شده، تأییدنشده | Completion claim lacks required verification |
| `completed_verified` | تکمیل راستی‌آزمایی‌شده | Acceptance and evidence checks passed |
| `unknown` | نامشخص | Evidence is insufficient or contradictory |
| `critical` | بحرانی | Stop and escalate immediately |
| `high` | زیاد | Material issue; blocks approval where relevant |
| `medium` | متوسط | Track and resolve with an owner |
| `low` | کم | Record and monitor |

## 7. Acronym index (alphabetical)

| Acronym | Full form | Persian |
|---|---|---|
| ACK | Acknowledgement | اعلام دریافت |
| AC | Acceptance Criteria | معیارهای پذیرش |
| AT | Audit Trail | ردپای ممیزی |
| BLD | Builder Agent | عامل سازنده |
| CD | Continuous Delivery | تحویل پیوسته |
| CI | Continuous Integration | یکپارچه‌سازی پیوسته |
| CP | Control Plane | صفحه کنترل |
| DC | Decision Card | کارت تصمیم |
| DF | Data Freshness | تازگی داده |
| DID | Decision ID | شناسه تصمیم |
| DOSA | Development Operations Supervisor Agent | عامل ناظر عملیات توسعه |
| DQ | Data Quality | کیفیت داده |
| EP | Execution Plane | صفحه اجرا |
| ESC | Escalation | ارجاع مدیریتی |
| ER | Evidence Record | رکورد شواهد |
| FN | False Negative | منفی کاذب |
| FP | False Positive | مثبت کاذب |
| HAG | Human Approval Gate | دروازه تأیید انسانی |
| HOA | Human Owner/Approver | مالک/تأییدکننده انسانی |
| HO | Human Owner | مالک انسانی |
| IR | Independent Reviewer | بازبین مستقل |
| LP | Least Privilege | حداقل سطح دسترسی |
| MSEI | Multi-Agent Systems Engineering Initiative | ابتکار مهندسی سامانه‌های چندعاملی |
| MR | Management Report | گزارش مدیریتی |
| MTTD | Mean Time to Detect | میانگین زمان کشف |
| MTTR | Mean Time to Resolve | میانگین زمان رفع |
| ORCH | Orchestrator | هماهنگ‌ساز |
| PLA | Planner Agent | عامل برنامه‌ریز |
| PR | Pull Request | درخواست ادغام تغییرات |
| RES | Researcher Agent | عامل پژوهشگر |
| RCA | Root Cause Analysis | تحلیل علت ریشه‌ای |
| RO | Read-Only | فقط‌خواندنی |
| SBA | Scope-Bound Approval | تأیید محدود به دامنه |
| SoD | Separation of Duties | تفکیک وظایف |
| SLO | Service-Level Objective | هدف سطح خدمت |
| SPR | Safety/Policy Reviewer | بازبین ایمنی/سیاست |
| VER | Verifier Agent | عامل راستی‌آزما |

## 8. Browsing and maintenance views

The glossary must be maintainable through at least these views:

1. **Alphabetical:** search by acronym or preferred term.
2. **By category:** project, architecture, agent roles, DOSA, workflow, quality, governance, states.
3. **By role:** terms used by each agent and the owner.
4. **By lifecycle:** planning, execution, review, verification, decision, audit.
5. **By status:** canonical, proposed, deprecated.
6. **By language:** English canonical term and Persian explanation.
7. **By usage surface:** code/API field, report, user interface, documentation.

For a future interactive glossary, expose filters for category, acronym, role, lifecycle, status, and language. The source of truth remains this version-controlled register; a UI must be generated from it rather than maintained as a competing dictionary.

## 9. Change control

A terminology change Pull Request must state:
- new or changed term;
- reason and affected documents/code/UI;
- preferred spelling and capitalization;
- acronym and expansion, if any;
- Persian equivalent;
- terms that may be confused with it;
- migration plan if an existing term is deprecated.

Do not silently rename fields in a published schema. Coordinate glossary changes with schema versioning.

## 10. Initial proposed terms needing owner confirmation

| Term | Proposal | Decision needed |
|---|---|---|
| DOSA | Canonical name for the development-operations oversight agent | Confirm the name and acronym |
| Decision Card | Standard owner-response unit | Confirm as the user-facing label |
| Management Report | Standard DOSA report | Confirm report naming |
| MSEI Glossary | Version-controlled terminology register | Confirm as the single source of truth |
| Evidence Record | Standard evidence object | Confirm naming and schema alignment |
