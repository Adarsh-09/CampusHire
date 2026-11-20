# CampusHire — Project Management Artifacts

This folder contains the complete software engineering and project management deliverables for CampusHire v1.0. Every document is written from the implemented codebase and uses Mermaid diagrams where a visual adds clarity.

---

## 1. Artifact index

| # | Artifact | What it covers | Formats |
| --- | --- | --- | --- |
| 1 | [SRS](SRS.md) | Scope, actors, 60+ numbered requirements, use cases, interfaces, non-functional requirements, traceability | Markdown, Mermaid |
| 2 | [System architecture](SYSTEM_ARCHITECTURE.md) | Context, containers, request sequences, deployment, security, ADRs, cross-cutting concerns | Markdown, Mermaid |
| 3 | [Database design](DATABASE_DESIGN.md) | ER diagram, seven table specifications, constraints, normalization, indexes, migrations, seed data | Markdown, Mermaid, SQL |
| 4 | [API documentation](API_DOCUMENTATION.md) | Conventions, role matrix, 49 endpoints, examples, error catalogue, cURL walkthrough | Markdown, JSON |
| 5 | [Test plan](TEST_PLAN.md) | Strategy, inventory, 70+ test cases, traceability, execution evidence, exit criteria | Markdown |
| 6 | [Risk management](RISK_MANAGEMENT.md) | Methodology, 16-risk register, mitigation plans, indicators, escalation | Markdown, Mermaid |
| 7 | [Quality management](QUALITY_MANAGEMENT.md) | ISO 25010 mapping, standards, gates, metrics, checklists, audits | Markdown, Mermaid |
| 8 | [Project schedule](PROJECT_SCHEDULE.md) | 13-week Gantt, milestones, dependencies, critical path, variance | Markdown, Mermaid |
| 9 | [WBS](WBS.md) | Five level-1 packages, 40+ work packages, estimates, dictionary | Markdown, Mermaid |
| 10 | [Resource allocation](RESOURCE_ALLOCATION.md) | Team roles, allocation profile, capacity, tooling, budget, onboarding | Markdown, Mermaid |
| 11 | [RACI matrix](RACI_MATRIX.md) | Responsibility assignments for every work package and key decision | Markdown |
| 12 | [Jira setup guide](JIRA_SETUP_GUIDE.md) | Project creation, workflow, fields, import steps, JQL, sprint plan, troubleshooting | Markdown, Mermaid |
| 13 | [Jira CSV pack](jira/) | 9 epics, 56 stories/tasks, 10 subtasks ready to import | CSV, Markdown |

---

## 2. Reading order for evaluation

```mermaid
flowchart LR
    A["README<br/>repository root"] --> B["SRS"]
    B --> C["Architecture"]
    C --> D["Database design"]
    D --> E["API documentation"]
    E --> F["Test plan"]
    F --> G["Risk and quality"]
    G --> H["Schedule, WBS, resources"]
    H --> I["Jira guide and CSVs"]
```

1. Start with the root [README](../README.md) to run the system and sign in.
2. Read the SRS to understand scope and requirements.
3. Read the architecture and database design for how it is built.
4. Use the API documentation to explore endpoints.
5. Review the test plan for evidence.
6. Review risk, quality, schedule and WBS for process maturity.
7. Import the Jira pack to inspect the delivery backlog.

---

## 3. Project snapshot

| Dimension | Value |
| --- | --- |
| Product | CampusHire — College Placement Management System |
| Version | 1.0.0 |
| Roles | Placement officer, student, company |
| Backend | Flask 3.1, SQLAlchemy, JWT, MySQL 8.4 |
| Frontend | React 18, Vite 6, Tailwind 3, Recharts |
| Screens | 17 routes, including 13 primary screens |
| Automated tests | 97 passing |
| Database tables | 7 |
| API endpoints | 49 |
| Seed dataset | 14 students, 8 companies, 13 jobs, 30 applications, 8 placements |
| Delivery duration | 13 weeks, 175 person-days |
| Team | 4 members with role overlap |
| Release status | Complete and verified |

---

## 4. Requirement coverage at a glance

| Area | Requirements | Implementation | Verified by |
| --- | --- | --- | --- |
| Authentication and RBAC | FR-AUTH-01…08 | `app/api/auth.py`, `utils/auth.py` | 17 auth tests, 22 authorization cases |
| Students | FR-STU-01…08 | `app/api/students.py` | 13 student tests |
| Companies | FR-COM-01…06 | `app/api/companies.py` | 15 company/job tests |
| Jobs | FR-JOB-01…08 | `app/api/jobs.py` | 15 company/job tests |
| Eligibility | FR-ELI-01…07 | `services/eligibility.py` | 13 unit tests + application guard |
| Applications | FR-APP-01…09 | `app/api/applications.py` | 16 application tests |
| Placements | FR-PLA-01…06 | `app/api/placements.py` | Workflow and integration tests |
| Analytics | FR-ANA-01…06 | `app/api/analytics.py`, dashboards | Integration and browser checks |
| UX | FR-UX-01…06 | `frontend/src` | Browser acceptance script |

Full mappings are in the [SRS traceability matrix](SRS.md#7-traceability-matrix) and [test plan](TEST_PLAN.md#7-requirement-traceability).

---

## 5. Key decisions recorded

| Decision | Where |
| --- | --- |
| Flask + SQLAlchemy + MySQL three-tier architecture | [ADR-01](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| JWT bearer tokens with role claims | [ADR-02](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| Pure, database-independent eligibility engine | [ADR-03](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| Automatic placement creation on Selected | [ADR-04](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| JSON columns for small lists | [ADR-05](SYSTEM_ARCHITECTURE.md#8-design-decisions), [normalization](DATABASE_DESIGN.md#4-normalization) |
| Exact decimals for CGPA and packages | [ADR-06](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| SQLite for tests, MySQL for production | [ADR-08](SYSTEM_ARCHITECTURE.md#8-design-decisions) |
| CSV-based Jira import | [ADR-10](SYSTEM_ARCHITECTURE.md#8-design-decisions) |

---

## 6. Evidence summary

| Evidence | Command or location | Result |
| --- | --- | --- |
| Automated tests | `cd backend && .venv/bin/python -m pytest -q` | 97 passed |
| Production build | `cd frontend && npm run build` | Success |
| API health | `curl http://127.0.0.1:5001/api/health` | `ok` |
| Migration upgrade | `flask --app run:app db upgrade` | Applied on SQLite |
| MySQL DDL | `flask --app run:app db upgrade --sql` | Valid MySQL DDL |
| Browser journeys | Test plan section 6 | All steps passed |
| Seed dataset | `flask --app run:app seed-reset` | Deterministic data |

### Environment limitation

A live MySQL server was not available in the build environment because the Docker daemon was not running and no local MySQL instance was installed. MySQL readiness is demonstrated through:

1. A compose file that defines MySQL 8.4 with a health check.
2. A migration generated from the models and validated in MySQL dialect offline.
3. A test suite that exercises all behaviour on SQLite.
4. A documented MySQL startup path.

This limitation is recorded in the [risk register](RISK_MANAGEMENT.md#3-risk-register) as R-01 and is not presented as a verified live run.

---

## 7. Submission checklist

- [x] Source code for backend and frontend
- [x] Working demo accounts and seeded data
- [x] Docker Compose for MySQL
- [x] Environment examples without secrets
- [x] Database migration
- [x] Automated test suite and results
- [x] SRS
- [x] System architecture with diagrams
- [x] Database design with ER diagram
- [x] API documentation
- [x] Test plan
- [x] Risk management
- [x] Quality management
- [x] Project schedule with Gantt
- [x] WBS with estimates
- [x] Resource allocation
- [x] RACI matrix
- [x] Jira setup guide
- [x] Jira CSV pack
- [x] Root README with setup and troubleshooting

---

## 8. Document control

| Document | Version | Owner | Last reviewed |
| --- | --- | --- | --- |
| SRS | 1.0 | Project lead | 19 Nov 2026 |
| Architecture | 1.0 | Project lead | 19 Nov 2026 |
| Database design | 1.0 | Backend lead | 19 Nov 2026 |
| API documentation | 1.0 | Backend lead | 19 Nov 2026 |
| Test plan | 1.0 | QA lead | 19 Nov 2026 |
| Risk management | 1.0 | Project lead | 19 Nov 2026 |
| Quality management | 1.0 | QA lead | 19 Nov 2026 |
| Schedule | 1.0 | Project lead | 19 Nov 2026 |
| WBS | 1.0 | Project lead | 19 Nov 2026 |
| Resources and RACI | 1.0 | Project lead | 19 Nov 2026 |
| Jira guide and CSV pack | 1.0 | QA/docs | 19 Nov 2026 |

Changes require a pull request, a version increment and an update to this index.
