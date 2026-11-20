# Work Breakdown Structure — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-WBS-001 |
| Version | 1.0 |
| Total effort | 175 person-days |
| Estimation method | Three-point estimate per work package, rounded to half-days |
| Related | [Schedule](PROJECT_SCHEDULE.md) · [RACI](RACI_MATRIX.md) · [Resources](RESOURCE_ALLOCATION.md) |

---

## 1. WBS hierarchy

```mermaid
flowchart TB
    P["1.0 CampusHire<br/>175 pd"]

    P --> M["1.0 Project management<br/>24 pd"]
    P --> R["2.0 Requirements and design<br/>18 pd"]
    P --> B["3.0 Backend platform<br/>45 pd"]
    P --> F["4.0 Frontend application<br/>48 pd"]
    P --> Q["5.0 Quality and delivery<br/>40 pd"]

    M --> M1["1.1 Initiation<br/>2 pd"]
    M --> M2["1.2 Planning<br/>3 pd"]
    M --> M3["1.3 Risk and quality planning<br/>3 pd"]
    M --> M4["1.4 Monitoring and reporting<br/>4 pd"]
    M --> M5["1.5 Documentation and submission<br/>12 pd"]

    R --> R1["2.1 Elicitation<br/>3 pd"]
    R --> R2["2.2 SRS<br/>4 pd"]
    R --> R3["2.3 Architecture<br/>3 pd"]
    R --> R4["2.4 Database and ER design<br/>3 pd"]
    R --> R5["2.5 Design system<br/>3 pd"]
    R --> R6["2.6 API contract<br/>2 pd"]

    B --> B1["3.1 Foundation<br/>4 pd"]
    B --> B2["3.2 Data layer<br/>5 pd"]
    B --> B3["3.3 Auth and RBAC<br/>5 pd"]
    B --> B4["3.4 Students<br/>4 pd"]
    B --> B5["3.5 Companies<br/>4 pd"]
    B --> B6["3.6 Jobs and criteria<br/>5 pd"]
    B --> B7["3.7 Eligibility engine<br/>4 pd"]
    B --> B8["3.8 Applications<br/>6 pd"]
    B --> B9["3.9 Placements<br/>3 pd"]
    B --> B10["3.10 Analytics<br/>3 pd"]
    B --> B11["3.11 Seed and utilities<br/>2 pd"]

    F --> F1["4.1 Scaffolding<br/>3 pd"]
    F --> F2["4.2 UI kit<br/>5 pd"]
    F --> F3["4.3 Auth screens<br/>3 pd"]
    F --> F4["4.4 App shell<br/>3 pd"]
    F --> F5["4.5 Dashboards<br/>4 pd"]
    F --> F6["4.6 Students<br/>4 pd"]
    F --> F7["4.7 Companies<br/>4 pd"]
    F --> F8["4.8 Jobs<br/>4 pd"]
    F --> F9["4.9 Eligibility<br/>4 pd"]
    F --> F10["4.10 Applications<br/>4 pd"]
    F --> F11["4.11 Placements<br/>3 pd"]
    F --> F12["4.12 Reports<br/>3 pd"]
    F --> F13["4.13 Profile and resume<br/>2 pd"]
    F --> F14["4.14 Routing and guards<br/>2 pd"]

    Q --> Q1["5.1 Test strategy<br/>3 pd"]
    Q --> Q2["5.2 Backend tests<br/>9 pd"]
    Q --> Q3["5.3 Integration tests<br/>4 pd"]
    Q --> Q4["5.4 UI verification<br/>5 pd"]
    Q --> Q5["5.5 Build and migration checks<br/>3 pd"]
    Q --> Q6["5.6 Documentation set<br/>9 pd"]
    Q --> Q7["5.7 Jira pack<br/>3 pd"]
    Q --> Q8["5.8 Demo and submission<br/>4 pd"]
```

---

## 2. Work package dictionary

### 1.0 Project management — 24 pd

| ID | Work package | Deliverables | Acceptance | Depends on |
| --- | --- | --- | --- | --- |
| 1.1 | Initiation | Repository, folder structure, tooling, decision log | Repo initialized; backend and frontend boot | — |
| 1.2 | Planning | WBS, schedule, RACI, resource plan | Plans approved and baselined | 1.1 |
| 1.3 | Risk and quality planning | Risk register, quality plan, test strategy | Registers reviewed; gates defined | 1.2 |
| 1.4 | Monitoring and reporting | Weekly status, milestone reviews, variance log | Progress tracked against WBS | 1.2 |
| 1.5 | Documentation and submission | SRS, architecture, DB, API, test, risk, quality, schedule, WBS, resources, Jira guide, README | All artifacts present, accurate and linked | 2.0–5.7 |

### 2.0 Requirements and design — 18 pd

| ID | Work package | Deliverables | Acceptance | Depends on |
| --- | --- | --- | --- | --- |
| 2.1 | Elicitation | Actors, journeys, feature list, scope boundary | Every role's needs captured; out-of-scope explicit | 1.1 |
| 2.2 | SRS | Functional and non-functional requirements with IDs | Requirements testable and traced | 2.1 |
| 2.3 | Architecture | Context, containers, sequences, deployment, ADRs | Reviewers agree on layering and security | 2.2 |
| 2.4 | Database and ER design | ER diagram, tables, constraints, indexes, normalization rationale | Schema supports every requirement; 3NF justified | 2.2 |
| 2.5 | Design system | Palette, typography, spacing, component inventory | Tokens defined in Tailwind; screens consistent | 2.2 |
| 2.6 | API contract | Envelope, endpoints, error codes, role matrix | Frontend and backend agree before implementation | 2.3, 2.4 |

### 3.0 Backend platform — 45 pd

| ID | Work package | Deliverables | Acceptance | Depends on |
| --- | --- | --- | --- | --- |
| 3.1 | Foundation | App factory, config, extensions, error handlers, JWT callbacks, CLI, health | App boots; errors use the envelope; health returns ok | 2.3 |
| 3.2 | Data layer | Seven models, relationships, constraints, initial migration | Migration applies; constraints verified | 2.4, 3.1 |
| 3.3 | Auth and RBAC | Register, login, me, update, password change, logout, guards | Tokens issued; roles enforced; inactive blocked | 3.2 |
| 3.4 | Students | List, create, detail, update, delete, self-service, resume upload/download, completion | CRUD and file flows pass tests | 3.3 |
| 3.5 | Companies | List, create with optional login, detail, self-update, delete | Ownership enforced; unique names | 3.3 |
| 3.6 | Jobs and criteria | CRUD, filters, visibility, applicants, eligible students, stats | Drafts hidden; criteria validated; ownership enforced | 3.5 |
| 3.7 | Eligibility engine | Pure evaluator with reasons and per-criterion checks | All boundary cases tested without a database | 3.6 |
| 3.8 | Applications | Apply guards, listing scope, detail, status workflow, withdrawal, auto-placement | Duplicate, deadline, eligibility and status rules hold | 3.7 |
| 3.9 | Placements | List scopes, create, detail, update, delete | Visibility rules; duplicate prevention | 3.8 |
| 3.10 | Analytics | Admin, student, company dashboards; reports | Metrics match seeded data | 3.9 |
| 3.11 | Seed and utilities | Realistic dataset, PDF resumes, validators, uploads, time helpers | `seed-reset` produces a working demo | 3.10 |

### 4.0 Frontend application — 48 pd

| ID | Work package | Deliverables | Acceptance | Depends on |
| --- | --- | --- | --- | --- |
| 4.1 | Scaffolding | Vite, Tailwind, router, Axios, contexts, base styles | Dev server and build work | 2.6 |
| 4.2 | UI kit | Buttons, inputs, cards, badges, tables, modals, feedback, stats, tabs, avatars | Components reused across screens | 4.1 |
| 4.3 | Auth screens | Login with demo autofill, two-mode registration | Both roles can register and sign in | 4.2, 3.3 |
| 4.4 | App shell | Sidebar, top bar, responsive layout, role navigation | Navigation matches role; mobile usable | 4.2 |
| 4.5 | Dashboards | Admin, student and company dashboards with charts | Metrics and charts load from APIs | 4.4, 3.10 |
| 4.6 | Students | Table with filters, create/edit modal, detail modal, delete | CRUD works; eligibility annotations render | 4.2, 3.4 |
| 4.7 | Companies | Company cards, create modal, delete, company profile | CRUD works; public preview accurate | 4.2, 3.5 |
| 4.8 | Jobs | Filterable cards, job form with criteria, detail modal, apply flow | Create/edit/delete; students can apply | 4.2, 3.6 |
| 4.9 | Eligibility | Student list view and admin/company reviewer | Every criterion and reason visible | 4.2, 3.7 |
| 4.10 | Applications | Pipeline table, detail modal, status workflow, withdraw, export | Status change refreshes and toasts | 4.2, 3.8 |
| 4.11 | Placements | Admin table and CRUD, student/company views | Role-specific visibility reflected | 4.2, 3.9 |
| 4.12 | Reports | Summary, bands, department coverage, recruiter table, CSV | Exports match on-screen data | 4.2, 3.10 |
| 4.13 | Profile and resume | Student/admin profile, resume upload, password change | Upload/download and validation work | 4.2, 3.4 |
| 4.14 | Routing and guards | Public-only guard, role guard, unauthorized, 404 | Wrong-role users redirected; unknown routes styled | 4.4 |

### 5.0 Quality and delivery — 40 pd

| ID | Work package | Deliverables | Acceptance | Depends on |
| --- | --- | --- | --- | --- |
| 5.1 | Test strategy | Scope, levels, environments, exit criteria | Plan reviewed | 2.2 |
| 5.2 | Backend tests | Auth, students, companies/jobs, eligibility, applications, authorization | All cases pass; regressions covered | 3.0 |
| 5.3 | Integration tests | Full season workflow | One test covers create → apply → select → place → report | 5.2 |
| 5.4 | UI verification | Browser script for three roles and CRUD flows | Every step passes without console errors | 4.0 |
| 5.5 | Build and migration checks | Production build, SQLite upgrade, MySQL DDL | All checks pass; limitations documented | 3.2, 4.0 |
| 5.6 | Documentation set | SRS, architecture, DB, API, test, risk, quality, schedule, WBS, resources, Jira guide | Complete, accurate, linked | 5.2–5.5 |
| 5.7 | Jira pack | Epics, issues, CSVs, import guide | Import succeeds; hierarchy preserved | 1.5, 5.6 |
| 5.8 | Demo and submission | Demo script, account checks, release checklist | All accounts work; repo clean; submission ready | 5.3–5.7 |

---

## 3. Effort summary

| Level 1 | Person-days | Share |
| --- | --- | --- |
| 1.0 Project management | 24 | 13.7% |
| 2.0 Requirements and design | 18 | 10.3% |
| 3.0 Backend platform | 45 | 25.7% |
| 4.0 Frontend application | 48 | 27.4% |
| 5.0 Quality and delivery | 40 | 22.9% |
| **Total** | **175** | **100%** |

```mermaid
pie showData
    title Effort by level-1 work package
    "Project management" : 24
    "Requirements and design" : 18
    "Backend platform" : 45
    "Frontend application" : 48
    "Quality and delivery" : 40
```

---

## 4. Estimation assumptions

1. One person-day equals six productive hours.
2. Estimates include implementation, self-review and unit verification, not meetings.
3. Reuse of the shared UI kit reduces later screen effort.
4. The eligibility engine and application workflow carry the most uncertainty and received the largest buffers.
5. Documentation is estimated separately because it is a graded deliverable.
6. Environment troubleshooting is absorbed by the schedule buffer, not by individual packages.

---

## 5. WBS rules

- Every deliverable has exactly one accountable owner in the RACI matrix.
- A work package is complete only when its acceptance criteria are met and evidence is recorded.
- Changes to scope create a new package or a formal change request; they never silently expand an existing one.
- The WBS is the basis for the Jira epic structure and the schedule.
