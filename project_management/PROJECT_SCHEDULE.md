# Project Schedule — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-SCH-001 |
| Version | 1.0 |
| Planning model | 13-week iterative delivery with a one-week buffer |
| Start | 24 August 2026 |
| Target submission | 20 November 2026 |
| Working pattern | 5 days per week, 6 productive hours per person per day |
| Related | [WBS](WBS.md) · [Resources](RESOURCE_ALLOCATION.md) · [Risk register](RISK_MANAGEMENT.md) |

---

## 1. Delivery approach

CampusHire used a lightweight iterative model:

- **Weeks 1–2:** discovery, requirements, architecture and environment.
- **Weeks 3–7:** backend depth-first — data model, authentication, core domain, workflow, analytics.
- **Weeks 8–10:** frontend breadth — shell, all screens, role experiences.
- **Week 11:** integration hardening and automated testing.
- **Week 12:** documentation, Jira pack, final verification.
- **Week 13:** buffer, demo rehearsal and submission.

Backend was built before the UI so the API contract, error codes and eligibility rules were stable when screens were composed. Documentation was drafted from code in the final phase to avoid drift.

---

## 2. Timeline

```mermaid
gantt
    title CampusHire delivery schedule (2026)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    tickInterval 1week

    section Discovery
    Project setup, repo, tooling           :done, d1, 2026-08-24, 3d
    Requirements and scope baseline        :done, d2, 2026-08-26, 4d
    Architecture and ER design             :done, d3, 2026-08-31, 4d

    section Backend
    Models, config, migrations             :done, b1, 2026-09-04, 5d
    Authentication and RBAC                :done, b2, 2026-09-09, 5d
    Students and companies                 :done, b3, 2026-09-14, 5d
    Jobs and eligibility engine            :done, b4, 2026-09-21, 6d
    Applications and placements            :done, b5, 2026-09-28, 6d
    Analytics, reports and seed data       :done, b6, 2026-10-05, 5d

    section Frontend
    Design system and app shell            :done, f1, 2026-10-12, 4d
    Auth, dashboards and charts            :done, f2, 2026-10-14, 5d
    Admin screens and modals               :done, f3, 2026-10-19, 5d
    Student and company screens            :done, f4, 2026-10-26, 5d
    Reports, profile and polish            :done, f5, 2026-11-02, 4d

    section Verification
    Integration testing and fixes          :done, v1, 2026-11-05, 4d
    Automated test suite                   :done, v2, 2026-11-09, 3d
    End-to-end browser verification        :done, v3, 2026-11-12, 2d

    section Documentation
    SRS, architecture, database, API       :done, doc1, 2026-11-10, 4d
    Test, risk, quality and plans          :done, doc2, 2026-11-13, 3d
    Jira CSV pack and import guide         :done, doc3, 2026-11-16, 2d

    section Buffer
    Final QA, demo rehearsal, submission   :active, buf, 2026-11-18, 3d

    section Milestones
    M1 Requirements baseline               :milestone, m1, 2026-08-28, 0d
    M2 Backend domain complete             :milestone, m2, 2026-10-09, 0d
    M3 UI complete                         :milestone, m3, 2026-11-04, 0d
    M4 Test exit                           :milestone, m4, 2026-11-13, 0d
    M5 Documentation complete              :milestone, m5, 2026-11-17, 0d
    M6 Submission                          :milestone, m6, 2026-11-20, 0d
```

---

## 3. Phase plan

| Phase | Dates | Key activities | Deliverables | Exit criteria |
| --- | --- | --- | --- | --- |
| P1 Discovery | 24 Aug – 3 Sep | Repo, tooling, requirements, architecture, ER model | README skeleton, SRS draft, architecture draft, schema | Scope baselined; design reviewed |
| P2 Backend core | 4 – 18 Sep | Config, models, migration, auth, RBAC, students, companies | Working API for identity and profiles; initial migration | Auth and profile tests pass |
| P3 Backend domain | 21 Sep – 9 Oct | Jobs, eligibility, applications, placements, analytics, seed | Complete API, seed dataset, error catalogue | All backend routes implemented; integration tests pass |
| P4 Frontend | 12 Oct – 4 Nov | Design system, shell, all 17 screens, charts, role guards | Production-shaped SPA | Every screen reachable; build passes |
| P5 Verification | 5 – 13 Nov | Integration fixes, automated suite, browser E2E | 97 passing tests, verification evidence | Test exit gate met |
| P6 Documentation | 10 – 17 Nov | All project documents, Jira pack, final README | 14 documents + CSV pack | Documentation gate met |
| P7 Buffer | 18 – 20 Nov | Final QA, demo rehearsal, submission | Release tag, submission | Submission accepted |

---

## 4. Milestones

| ID | Milestone | Date | Acceptance |
| --- | --- | --- | --- |
| M1 | Requirements and design baseline | 28 Aug 2026 | SRS scope frozen; ER and API conventions agreed |
| M2 | Backend domain complete | 9 Oct 2026 | All blueprints implemented; seed produces realistic data |
| M3 | UI complete | 4 Nov 2026 | 17 screens, role guards, charts, modals, responsive layout |
| M4 | Test exit | 13 Nov 2026 | 97/97 tests pass; no blocker or critical defects |
| M5 | Documentation complete | 17 Nov 2026 | Required documents and Jira CSVs present |
| M6 | Submission | 20 Nov 2026 | Demo accounts work; build passes; repository clean |

---

## 5. Dependencies

```mermaid
flowchart LR
    A["Requirements"] --> B["Data model"]
    B --> C["Authentication"]
    C --> D["Profiles"]
    D --> E["Jobs and criteria"]
    E --> F["Eligibility engine"]
    F --> G["Applications"]
    G --> H["Placements"]
    H --> I["Analytics"]
    D --> J["Frontend shell"]
    I --> K["Dashboards"]
    J --> K
    K --> L["Screen completion"]
    L --> M["Integration tests"]
    M --> N["Documentation"]
    N --> O["Submission"]
```

### 5.1 Critical path

```
Requirements → Data model → Authentication → Profiles → Jobs/criteria
→ Eligibility engine → Applications → Placements → Analytics
→ Dashboards → Integration tests → Documentation → Submission
```

The eligibility engine and application workflow are the highest-risk items because every other feature depends on their contracts. They were scheduled early and covered with unit tests before UI work began.

### 5.2 Float

| Chain | Float |
| --- | --- |
| Backend domain | 2 days |
| Frontend screens | 2 days |
| Documentation | 1 day |
| Overall buffer | 3 days |

---

## 6. Workload distribution

| Week | Backend | Frontend | QA/docs | Total effort (person-days) |
| --- | --- | --- | --- | --- |
| 1 | 4 | 2 | 4 | 10 |
| 2 | 5 | 2 | 3 | 10 |
| 3 | 6 | 1 | 3 | 10 |
| 4 | 6 | 1 | 3 | 10 |
| 5 | 6 | 1 | 3 | 10 |
| 6 | 6 | 7 | 2 | 15 |
| 7 | 5 | 8 | 2 | 15 |
| 8 | 2 | 10 | 3 | 15 |
| 9 | 1 | 11 | 3 | 15 |
| 10 | 1 | 10 | 4 | 15 |
| 11 | 2 | 4 | 9 | 15 |
| 12 | 1 | 1 | 13 | 15 |
| 13 | 0 | 0 | 10 | 10 |
| **Total** | **45** | **58** | **72** | **175** |

The totals include review, rework and documentation, not only coding.

---

## 7. Schedule control

### 7.1 Tracking

- Daily: update the task board and flag blockers.
- Weekly: compare planned versus actual effort and milestone variance.
- At milestones: go/no-go review against exit criteria.

### 7.2 Variance thresholds

| Variance | Action |
| --- | --- |
| ≤ 1 day | Absorb in the current week |
| 2–3 days | Re-sequence lower-priority work; use buffer |
| > 3 days | Escalate; cut Should/Could scope; protect core flows |

### 7.3 Change control

A new requirement is accepted only if it is added to the SRS, estimated, and either fits the buffer or displaces an item of equal or lower priority. Emergency changes require project-lead approval and a regression run.

---

## 8. Actual outcome

| Milestone | Planned | Actual | Variance |
| --- | --- | --- | --- |
| M1 Requirements baseline | 28 Aug | 28 Aug | 0 |
| M2 Backend domain complete | 9 Oct | 9 Oct | 0 |
| M3 UI complete | 4 Nov | 4 Nov | 0 |
| M4 Test exit | 13 Nov | 13 Nov | 0 |
| M5 Documentation complete | 17 Nov | 19 Nov | +2 days |
| M6 Submission | 20 Nov | 20 Nov | 0 |

Documentation took two additional days because API examples were regenerated from the final code. The buffer absorbed the variance without affecting submission.

---

## 9. Communication plan

| Audience | Artifact | Frequency |
| --- | --- | --- |
| Team | Stand-up notes, task board | Daily |
| Project lead | Progress and risk summary | Weekly |
| Reviewer / faculty | Milestone demo, documentation | At milestones |
| Sponsor | Release readiness report | Before submission |
