# Risk Management Plan — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-RISK-001 |
| Version | 1.0 |
| Owner | Project lead |
| Review cadence | Weekly during delivery; at each milestone |
| Related | [Quality plan](QUALITY_MANAGEMENT.md) · [Schedule](PROJECT_SCHEDULE.md) |

---

## 1. Purpose

Identify, assess and control risks that could prevent CampusHire from meeting its scope, schedule, quality or security goals. The register is a living artifact: risks are reviewed weekly, new risks are added during retrospectives, and closed risks retain their history.

---

## 2. Methodology

### 2.1 Assessment scales

**Probability**

| Level | Score | Definition |
| --- | --- | --- |
| Very low | 1 | Unlikely within the project |
| Low | 2 | Possible once |
| Medium | 3 | May occur |
| High | 4 | Likely to occur |
| Very high | 5 | Expected |

**Impact**

| Level | Score | Definition |
| --- | --- | --- |
| Negligible | 1 | Cosmetic or no schedule effect |
| Minor | 2 | Small rework, no milestone effect |
| Moderate | 3 | Feature delay, workaround exists |
| Major | 4 | Milestone slip, scope cut |
| Severe | 5 | Project failure, data breach or unsafe release |

**Exposure = Probability × Impact**

| Exposure | Band | Response |
| --- | --- | --- |
| 15–25 | Critical | Immediate mitigation; escalate to sponsor |
| 8–14 | High | Active mitigation with owner and date |
| 4–7 | Medium | Monitor and plan contingency |
| 1–3 | Low | Accept and review |

```mermaid
quadrantChart
    title Risk exposure matrix
    x-axis Low probability --> High probability
    y-axis Low impact --> High impact
    quadrant-1 Mitigate now
    quadrant-2 Plan contingency
    quadrant-3 Monitor
    quadrant-4 Accept
    R1 Environment: [0.75, 0.85]
    R2 Scope creep: [0.7, 0.7]
    R3 Auth bypass: [0.25, 0.95]
    R4 Data integrity: [0.35, 0.8]
    R5 Schedule slip: [0.6, 0.65]
    R6 UX inconsistency: [0.45, 0.45]
    R7 MySQL drift: [0.55, 0.6]
    R8 Upload abuse: [0.3, 0.65]
    R9 Seed staleness: [0.2, 0.3]
    R10 Knowledge loss: [0.3, 0.75]
    R11 Browser issues: [0.4, 0.35]
    R12 Documentation drift: [0.5, 0.4]
```

### 2.2 Risk lifecycle

```mermaid
flowchart LR
    Identify["Identify"] --> Assess["Assess probability and impact"]
    Assess --> Plan["Choose response:<br/>avoid, mitigate, transfer, accept"]
    Plan --> Implement["Implement and assign owner"]
    Implement --> Monitor["Monitor triggers weekly"]
    Monitor --> Review{"Exposure changed?"}
    Review -- yes --> Assess
    Review -- no --> Monitor
    Monitor --> Close["Close when obsolete"]
```

### 2.3 Response types

| Type | Meaning | Example |
| --- | --- | --- |
| Avoid | Remove the cause | Drop an unsupported integration |
| Mitigate | Reduce probability or impact | Add tests, validation, fallbacks |
| Transfer | Shift ownership | Use managed MySQL with backups |
| Accept | Acknowledge with contingency | Document a known limitation |

---

## 3. Risk register

| ID | Risk | Category | P | I | Exposure | Response | Owner | Trigger | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | Docker daemon or MySQL unavailable on the evaluation machine, blocking live database verification | Environment | 4 | 5 | **20 Critical** | Provide SQLite demo path, offline MySQL DDL validation, documented setup and troubleshooting; test on a second machine if possible | DevOps lead | `docker compose up` fails or port 3306 unreachable | Open — mitigated |
| R-02 | Scope creep from extra features (notifications, interviews, multi-college) delays core delivery | Schedule | 4 | 4 | **16 Critical** | Freeze v1.0 scope in the SRS; park extras in the backlog; weekly scope review | Product owner | New feature request after baseline | Open — controlled |
| R-03 | Authorization bypass exposes another user's data | Security | 2 | 5 | **10 High** | Central `role_required` guard, ownership checks, 22 authorization tests, code review of every route | Backend lead | Any route missing a guard | Open — mitigated |
| R-04 | Data inconsistency between applications and placements | Data | 2 | 5 | **10 High** | Single transaction for status change, unique constraints, integration test for Selected and reversal | Backend lead | Duplicate or orphan placement query returns rows | Open — mitigated |
| R-05 | Schedule slip in the final documentation and verification phase | Schedule | 3 | 4 | **12 High** | Parallelize documentation, keep templates ready, reserve a buffer week, prioritize must-have artifacts | Project lead | Any milestone > 2 days late | Open — monitored |
| R-06 | UI inconsistency or inaccessible components across 17 screens | Quality | 3 | 3 | **9 High** | Shared UI primitives, design tokens, browser walkthrough, build gate | Frontend lead | Visual defect found in review | Open — mitigated |
| R-07 | Schema drift between SQLAlchemy models and migrations | Technical | 3 | 4 | **12 High** | Single initial migration, review generated revisions, test upgrade on empty DB, offline MySQL DDL check | Backend lead | `db migrate` produces unexpected diff | Open — mitigated |
| R-08 | Malicious or oversized resume upload | Security | 2 | 4 | **8 High** | Extension allow-list, 5 MB cap, generated filenames, authorization on download, no execution path | Backend lead | Upload rejected or unusual file observed | Open — mitigated |
| R-09 | Seeded demo data becomes stale or unrealistic | Demo quality | 2 | 3 | **6 Medium** | Relative deadlines from current date, deterministic seed, documented reset command | Data owner | Demo shows past deadlines or empty dashboards | Open — mitigated |
| R-10 | Single-person knowledge concentration | Team | 2 | 4 | **8 High** | Documentation, code comments, pair reviews, reproducible setup, no hidden manual steps | Project lead | Key member unavailable | Open — mitigated |
| R-11 | Browser-specific layout or chart issues | Quality | 2 | 3 | **6 Medium** | Responsive breakpoints, evergreen browser targets, manual checks at mobile and desktop widths | Frontend lead | Layout breaks at a supported width | Open — monitored |
| R-12 | Documentation diverges from implementation | Quality | 3 | 3 | **9 High** | Document from code, final verification pass, link checks, review against endpoints and schema | Project lead | Reviewer finds a mismatch | Open — mitigated |
| R-13 | JWT stored in `localStorage` is exposed by an XSS flaw | Security | 2 | 4 | **8 High** | React escaping by default, no `dangerouslySetInnerHTML`, documented cookie migration path, short token lifetime | Security lead | Any raw HTML injection point added | Accepted — documented |
| R-14 | No live MySQL performance or concurrency validation | Technical | 3 | 3 | **9 High** | Index review, bounded pagination, unique constraints, plan a MySQL smoke test when a database is available | Backend lead | Slow query or duplicate insert under load | Open — monitored |
| R-15 | Test suite passes on SQLite but a MySQL-specific behavior differs | Technical | 2 | 3 | **6 Medium** | Use portable SQLAlchemy constructs, validate migration DDL, avoid SQLite-only functions, keep raw SQL minimal | Backend lead | A test passes locally but fails on MySQL | Open — monitored |
| R-16 | Lost work due to uncommitted changes | Delivery | 2 | 3 | **6 Medium** | Git repository, `.gitignore` for secrets and artifacts, commit at milestones, local backups | Project lead | Uncommitted work older than a day | Open — controlled |

---

## 4. Detailed mitigation plans

### R-01 — Database environment unavailable

**Why it matters:** MySQL is the production target; without a running service the evaluator cannot see live persistence.

**Actions**

1. Ship a tested SQLite demo path with the same migrations.
2. Validate MySQL DDL offline with `flask db upgrade --sql`.
3. Document both `docker compose` and `docker-compose` commands.
4. Include a troubleshooting table for connection errors.
5. Provide seed-reset commands so recovery is one step.

**Contingency:** Demonstrate on SQLite, show the validated MySQL DDL and explain the environment limitation honestly. Do not claim live MySQL verification.

**Residual exposure:** 4 × 3 = 12 (High) until a live MySQL run is completed.

### R-02 — Scope creep

**Actions**

1. Baseline the SRS and treat additions as change requests.
2. Maintain a backlog and a "not in v1.0" list.
3. Timebox each module and protect the verification week.
4. Ask: does this requirement appear in the SRS? If not, defer.

**Contingency:** Drop Should/Could requirements in reverse priority order; never drop authentication, eligibility or applications.

### R-03 — Authorization bypass

**Actions**

1. Every privileged route uses `@role_required`.
2. Resource ownership is checked explicitly for company jobs, applications, students and resumes.
3. The test suite calls endpoints directly with wrong roles, not through the UI.
4. Review each new endpoint against the role matrix.

**Contingency:** Disable the affected route, patch, add a regression test, re-run the full suite.

### R-04 — Application/placement inconsistency

**Actions**

1. Status change and placement write share one transaction.
2. Unique constraints enforce one application and one placement per student and job.
3. Integration test covers Selected creation and reversal.
4. Provide SQL integrity queries in the database design.

### R-05 — Schedule slip

**Actions**

1. Build the hardest modules first: eligibility, applications, placements.
2. Keep documentation templates ready before the final week.
3. Reserve one buffer week.
4. Track progress against the WBS weekly.

### R-07 — Schema drift

**Actions**

1. One reviewed migration for the initial schema.
2. Compare models with the migration after any change.
3. Upgrade an empty database as part of release checks.
4. Never hand-edit applied revisions.

### R-13 — Token storage trade-off

**Decision:** `localStorage` keeps the SPA simple for an academic release.

**Controls:** React escapes rendered content; the app does not inject HTML; tokens expire; a Content Security Policy should be added at the proxy in production.

**Migration path:** move to `HttpOnly`, `Secure`, `SameSite=Strict` cookies with CSRF tokens and refresh rotation.

---

## 5. Monitoring and reporting

| Activity | Frequency | Output |
| --- | --- | --- |
| Risk review | Weekly | Updated register, exposure changes |
| Milestone review | At each milestone | Go/no-go decision, escalated risks |
| Test run | Every change | Pass/fail evidence, new defects |
| Dependency check | Weekly | Outdated or vulnerable packages |
| Backup verification | Weekly during the season | Restore test result |

### 5.1 Key risk indicators

| Indicator | Green | Amber | Red |
| --- | --- | --- | --- |
| Automated tests passing | 100% | 95–99% | < 95% |
| Open critical/high defects | 0 | 1–2 | ≥ 3 |
| Milestone variance | ≤ 1 day | 2–3 days | > 3 days |
| Unauthorized access findings | 0 | — | ≥ 1 |
| Documentation coverage of features | 100% | 90–99% | < 90% |

### 5.2 Escalation

| Exposure | Escalate to | Response time |
| --- | --- | --- |
| Critical (15–25) | Project sponsor and lead | Same day |
| High (8–14) | Project lead | 2 working days |
| Medium (4–7) | Workstream owner | Next weekly review |
| Low (1–3) | Team | Next retrospective |

---

## 6. Closed and accepted risks

| ID | Decision | Rationale | Review date |
| --- | --- | --- | --- |
| R-13 | Accepted | Cookie migration is out of scope; documented for production hardening | Next release |
| R-16 | Controlled | Git initialized; secrets excluded | Each commit |

---

## 7. Lessons applied

1. Environment assumptions must be tested on day one, not in the final week.
2. Authorization belongs in tests, not only in code review.
3. Derived records (placements) need explicit lifecycle rules and reversal tests.
4. Documentation written from code stays accurate; documentation written from memory drifts.
5. A deterministic seed is a feature: it makes demos and screenshots reproducible.
