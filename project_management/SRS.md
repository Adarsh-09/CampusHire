# Software Requirements Specification — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-SRS-001 |
| Version | 1.0 |
| Status | Approved for evaluation |
| Product | CampusHire — College Placement Management System |
| Date | 19 November 2026 |
| Related documents | [Architecture](SYSTEM_ARCHITECTURE.md) · [Database](DATABASE_DESIGN.md) · [API](API_DOCUMENTATION.md) · [Test plan](TEST_PLAN.md) |

---

## 1. Introduction

### 1.1 Purpose

This SRS defines the functional and non-functional requirements for CampusHire, a web application that manages the campus placement lifecycle for an engineering college. It is the reference for implementation, testing and acceptance.

### 1.2 Scope

CampusHire supports three actors — placement officer (admin), student and recruiting company — across one placement season. In scope:

- Student academic and resume profiles.
- Recruiter profiles and recruitment status.
- Job opportunities with structured eligibility criteria.
- Automatic eligibility evaluation with explicit rejection reasons.
- Application submission, duplicate prevention, tracking and stage transitions.
- Automatic placement records and offer management.
- Dashboards and season reports.
- JWT-based authentication and role-based authorization.
- MySQL persistence, schema migrations and realistic seed data.

Out of scope for v1.0:

- Multi-college tenancy.
- Online assessments, interview scheduling and calendar integration.
- Email/SMS notifications and password-reset email delivery.
- Payment processing.
- Native mobile applications.
- Single sign-on with a college identity provider.
- Offer acceptance by students (offers are published by the placement cell).

### 1.3 Definitions

| Term | Meaning |
| --- | --- |
| Placement officer / admin | College staff member who runs the placement season |
| Recruiter / company | Organisation account that posts opportunities and reviews applicants |
| Eligibility criteria | Structured constraints on CGPA, backlogs, branch, graduation year and resume |
| Application status | One of Applied, Under Review, Shortlisted, Interview, Selected, Rejected |
| Placement result | A published offer connecting a student, company and optionally a job |
| Season | An academic placement cycle, normally one graduating batch |

### 1.4 References

- IEEE 830-1998 recommended practice for software requirements specifications.
- Flask 3.1, SQLAlchemy 2.x, MySQL 8.4, React 18 and Vite 6 documentation.
- CampusHire repository: `README.md`, `project_management/`.

### 1.5 Overview

Section 2 describes the product context and users. Section 3 enumerates system features and acceptance criteria. Section 4 covers external interfaces. Section 5 lists non-functional requirements. Section 6 defines data requirements, section 7 maps requirements to implementation and tests, and section 8 records assumptions and limitations.

---

## 2. Overall description

### 2.1 Product perspective

CampusHire is a new, self-contained system. It replaces spreadsheet- and email-based placement coordination with a single transactional database and three role-specific experiences. It exposes a stateless JSON API consumed by a React SPA; either tier can be scaled or replaced independently.

### 2.2 Product functions

1. Register and authenticate students and companies; provision admin accounts through seeding.
2. Maintain student profiles, academic records and resumes.
3. Maintain recruiting companies and their recruitment status.
4. Publish job opportunities with structured eligibility criteria.
5. Evaluate any student against any job, with reasons per criterion.
6. Submit applications with duplicate, deadline, status and eligibility guards.
7. Track applications through a controlled status workflow.
8. Generate placement records automatically when a candidate is selected.
9. Manage offer records manually, including publication state.
10. Provide role-specific dashboards and season-wide analytics.
11. Enforce authorization for every operation.

### 2.3 User classes

| Actor | Description | Frequency | Key needs |
| --- | --- | --- | --- |
| Placement officer (admin) | Runs the season, maintains data, publishes results | Daily during season | Complete visibility, bulk oversight, accurate reports, control over outcomes |
| Student | Final-year candidate seeking a role | Weekly during season | Discover eligible roles, apply confidently, track progress, know rejection reasons |
| Company | Recruiter hiring on campus | Weekly during season | Post roles, reach qualified candidates, review profiles, move candidates through stages |

### 2.4 Operating environment

- Server: Linux/macOS with Python 3.11+, 2 vCPU and 2 GB RAM minimum for evaluation.
- Database: MySQL 8.0+ (8.4 in Docker Compose) with `utf8mb4`.
- Client: evergreen Chrome, Edge, Firefox or Safari; responsive from 360 px to desktop.
- Network: HTTPS in production; the SPA and API may be same-origin behind a reverse proxy.
- Development: Vite dev server on 5173 proxying `/api` to Flask on 5001.

### 2.5 Design and implementation constraints

- REST over HTTP with JSON; no server-side HTML rendering.
- JWT bearer tokens; stateless API; no server session store.
- SQLAlchemy ORM and Alembic migrations; MySQL is the production dialect.
- Resume files stored on the server filesystem, maximum 5 MB, PDF/DOC/DOCX only.
- The frontend uses React, Vite, Tailwind CSS, Lucide icons, Axios and Recharts.
- All responses use the envelope defined in the API documentation.

### 2.6 Assumptions and dependencies

- A student has exactly one user account and one academic profile.
- A company has exactly one user account and one company profile.
- Jobs belong to exactly one company.
- A student may have at most one application per job and one placement per job.
- The placement cell is authoritative for offer data.
- Email delivery is not required; accounts are created by registration or seeding.
- System time is UTC and is the reference for deadlines.

---

## 3. System features

Each requirement has a stable identifier used in the traceability matrix and tests.

### 3.1 Authentication and account management

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-AUTH-01 | A student or company can register with validated identity, profile and password fields. Admins cannot self-register. | Must |
| FR-AUTH-02 | Email uniqueness is enforced case-insensitively; student enrollment numbers and company names are unique. | Must |
| FR-AUTH-03 | A registered user receives a JWT access token and their profile in the response. | Must |
| FR-AUTH-04 | Login accepts email and password and returns the same generic error for unknown accounts and wrong passwords. | Must |
| FR-AUTH-05 | Deactivated accounts are denied access even with valid credentials. | Must |
| FR-AUTH-06 | The current user can read and update their name and phone, and change their password after confirming the current one. | Should |
| FR-AUTH-07 | Expired, invalid and missing tokens produce distinct 401 error codes. | Must |
| FR-AUTH-08 | Logout is exposed as an explicit endpoint even though JWTs are stateless. | Could |

**Acceptance criteria (FR-AUTH-01/03):** posting a valid student registration returns `201`, a bearer token, and a user whose `role` is `student`; the created student appears in the admin list.

### 3.2 Student management

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-STU-01 | Admins can list students with pagination, text search (name, email, enrollment), department, graduation year and placed/unplaced filters. | Must |
| FR-STU-02 | Admins can create a student account and profile with a default or supplied temporary password. | Must |
| FR-STU-03 | Admins can view and edit any student profile, including academic fields and contact details. | Must |
| FR-STU-04 | Admins can delete a student; the linked user, applications, placements and resume are removed. | Must |
| FR-STU-05 | Students can read and update their own profile and see a profile-completion percentage. | Must |
| FR-STU-06 | Students can upload, replace and download a resume; allowed types are PDF, DOC and DOCX up to 5 MB. | Must |
| FR-STU-07 | A company can view a student profile or resume only if that student applied to one of the company's jobs. | Must |
| FR-STU-08 | The student list can be annotated with eligibility for a selected job. | Should |

### 3.3 Company management

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-COM-01 | Admins can list companies with search, industry and recruitment-status filters. | Must |
| FR-COM-02 | Admins can create a company, optionally with a login account and temporary password. | Must |
| FR-COM-03 | Admins can edit or delete any company; deleting removes its jobs, applications and placements. | Must |
| FR-COM-04 | A company can read and update its own profile and recruitment status. | Must |
| FR-COM-05 | Company names are unique case-insensitively. | Must |
| FR-COM-06 | All authenticated roles can browse company summaries; contacts are only editable by the owner or an admin. | Should |

### 3.4 Job opportunity management

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-JOB-01 | Admins can post opportunities for any company; companies can post only for themselves. | Must |
| FR-JOB-02 | A job records title, description, responsibilities, type, work mode, location, package, openings, deadline and status. | Must |
| FR-JOB-03 | Job types are Full-time and Internship; work modes are On-campus, Hybrid and Remote; statuses are Open, Closed and Draft. | Must |
| FR-JOB-04 | Each job has eligibility criteria: minimum CGPA, maximum backlogs, allowed branches, graduation year, resume requirement and free-text additional requirements. | Must |
| FR-JOB-05 | Students never see Draft jobs. | Must |
| FR-JOB-06 | Admins and companies can list applicants, eligible students and per-stage statistics for manageable jobs. | Should |
| FR-JOB-07 | Only the owning company or an admin can edit or delete a job. | Must |
| FR-JOB-08 | Jobs past their deadline are treated as closed for applications even if status is Open. | Must |

### 3.5 Eligibility engine

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-ELI-01 | The engine evaluates CGPA, backlogs, branch, graduation year and resume against job criteria. | Must |
| FR-ELI-02 | The result contains an overall boolean, a list of human-readable failure reasons and a per-criterion check with required value, actual value, pass flag and message. | Must |
| FR-ELI-03 | An empty branch list means all branches are eligible. | Must |
| FR-ELI-04 | Missing criteria means the role is open on the structured dimensions. | Must |
| FR-ELI-05 | Students can evaluate themselves against a job; admins and companies can evaluate any student against a manageable job. | Must |
| FR-ELI-06 | The engine is usable without Flask or a database session, accepting models or plain dictionaries. | Should |
| FR-ELI-07 | Application submission reuses the same engine; an ineligible student receives `403 not_eligible` with reasons and checks. | Must |

**Acceptance criteria (FR-ELI-02/07):** a student with CGPA 6.70 against a 7.50 minimum receives `eligible: false` and a reason naming both values; the UI shows the failed criterion.

### 3.6 Applications and status workflow

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-APP-01 | A student can apply to an open job before its deadline with an optional cover note. | Must |
| FR-APP-02 | Duplicate applications are rejected with `409 duplicate_application` and the existing application ID and status. | Must |
| FR-APP-03 | Ineligible, closed, expired and missing-profile applications are rejected with specific errors. | Must |
| FR-APP-04 | Students see only their own applications; companies see only applications to their jobs; admins see all. | Must |
| FR-APP-05 | Application lists support pagination, status, job, department, company and candidate-search filters. | Must |
| FR-APP-06 | Admins and owning companies can move an application to any of the six statuses and attach a recruiter note. | Must |
| FR-APP-07 | Setting a status to Selected creates exactly one placement record for that student and job; leaving Selected removes it. | Must |
| FR-APP-08 | Students can withdraw applications only while Applied or Under Review. | Must |
| FR-APP-09 | Status changes update `status_updated_at`. | Should |

### 3.7 Placement results

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-PLA-01 | Admins can create a placement with student, optional job, company, role, package, location, offer date, publication state and notes. | Must |
| FR-PLA-02 | Duplicate placement records for the same student and job are rejected. | Must |
| FR-PLA-03 | Admins can edit and delete placements. | Must |
| FR-PLA-04 | Students see published placements only; companies see placements attributed to them. | Must |
| FR-PLA-05 | Placement lists support pagination and company, department and year filters. | Should |
| FR-PLA-06 | A student profile reports `is_placed` and the most recent placement. | Must |

### 3.8 Analytics and reporting

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-ANA-01 | The admin dashboard reports total and placed students, placement rate, offers, average and highest package, active jobs, applications and company count. | Must |
| FR-ANA-02 | Admin analytics include pipeline counts by status, department coverage, eight-month offer trend, top recruiters and recent applications. | Must |
| FR-ANA-03 | The student dashboard reports application counts, in-progress applications, interviews, offers, eligible-versus-open roles, recommended jobs and profile completion. | Must |
| FR-ANA-04 | The company dashboard reports jobs, applications, funnel counts, offers, average package, recent candidates and its roles. | Must |
| FR-ANA-05 | The reports endpoint returns season summary, package bands, department coverage, recruiter contribution and placement rows, optionally filtered by year. | Must |
| FR-ANA-06 | Reports can be exported to CSV from the frontend. | Should |

### 3.9 Cross-cutting experience

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-UX-01 | The UI is responsive and usable from 360 px to 1920 px. | Should |
| FR-UX-02 | Every data screen provides loading, empty and error states. | Should |
| FR-UX-03 | Destructive actions require confirmation; successful mutations show a toast. | Should |
| FR-UX-04 | Route guards redirect unauthenticated users to login and wrong-role users to an access-restricted page. | Must |
| FR-UX-05 | Eligibility is presented per criterion with explicit reasons. | Must |
| FR-UX-06 | Tables and charts remain readable at 100% browser zoom on a 1366 px display. | Should |

### 3.10 Use cases

```mermaid
flowchart LR
    Admin([Placement Officer])
    Student([Student])
    Company([Recruiter])

    subgraph CampusHire
        UC1[Manage students]
        UC2[Manage companies]
        UC3[Manage opportunities]
        UC4[Evaluate eligibility]
        UC5[Track applications]
        UC6[Update candidate status]
        UC7[Publish placement results]
        UC8[View analytics and reports]
        UC9[Maintain profile and resume]
        UC10[Apply to opportunity]
        UC11[Review applicants]
    end

    Admin --> UC1
    Admin --> UC2
    Admin --> UC3
    Admin --> UC4
    Admin --> UC5
    Admin --> UC7
    Admin --> UC8

    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC9
    Student --> UC10

    Company --> UC3
    Company --> UC4
    Company --> UC11
    Company --> UC6
    Company --> UC9
```

#### UC-01 Apply to an opportunity

| Field | Detail |
| --- | --- |
| Actor | Student |
| Preconditions | Authenticated as student; profile exists; job is Open and before deadline |
| Main flow | 1. Student opens a job. 2. System returns details and live eligibility. 3. Student selects Apply and optionally adds a cover note. 4. System re-evaluates eligibility and checks duplicates. 5. System creates an Applied application and returns it. |
| Alternate flows | A1 Not eligible → 403 with reasons. A2 Duplicate → 409 with existing application. A3 Closed/expired → 409. |
| Postconditions | One application exists; job applicant count increases. |

#### UC-02 Move a candidate to Selected

| Field | Detail |
| --- | --- |
| Actor | Admin or owning company |
| Preconditions | Application exists; actor may manage it |
| Main flow | 1. Actor opens the application. 2. Selects Selected and optionally writes a note. 3. System validates the status. 4. System updates the application and creates a placement if none exists. 5. System returns the application and the placement. |
| Alternate flows | A1 Placement already exists → no duplicate created. A2 Leave Selected → stale placement removed. |
| Postconditions | Application status is Selected; a published placement exists. |

#### UC-03 Review eligibility for a role

| Field | Detail |
| --- | --- |
| Actor | Student, admin or company |
| Preconditions | Job exists and is visible to the actor |
| Main flow | 1. Actor requests evaluation. 2. System loads student and criteria. 3. Engine evaluates every criterion. 4. System returns pass/fail with messages. |
| Postconditions | No data changes. |

---

## 4. External interface requirements

### 4.1 User interfaces

- Single-page application with a persistent sidebar, top bar, content area and toast region.
- Public screens: login and registration.
- Authenticated shell: role-aware navigation, page header, data tables, cards, charts and modals.
- Colour system: navy `#0f2038` for structure, brand blue `#2563eb` for actions, semantic green/amber/red for states.
- Typography: Inter for body, Plus Jakarta Sans for display headings.
- Accessibility: labelled form controls, keyboard-dismissible modals, visible focus rings, colour not used as the sole status signal.

### 4.2 API interfaces

- JSON over HTTP; base path `/api`.
- Bearer JWT in `Authorization`.
- Uniform success and error envelopes.
- Full endpoint catalogue in [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

### 4.3 Database interfaces

- MySQL 8 via PyMySQL with `utf8mb4`.
- Seven tables; schema managed by Alembic.
- Details in [DATABASE_DESIGN.md](DATABASE_DESIGN.md).

### 4.4 File interfaces

- Resume upload via `multipart/form-data` field `resume`.
- Accepted extensions: `pdf`, `doc`, `docx`; maximum 5 MB.
- Stored server-side with generated names; original name retained for download.
- Seeded resumes are valid one-page PDFs.

---

## 5. Non-functional requirements

### 5.1 Performance

| ID | Requirement | Target |
| --- | --- | --- |
| NFR-PERF-01 | API read latency for seeded-scale data | p95 < 300 ms locally |
| NFR-PERF-02 | Dashboard payload | < 500 ms at 100 students / 1000 applications |
| NFR-PERF-03 | Frontend initial load on a warm cache | < 2 s on a typical campus network |
| NFR-PERF-04 | Collection endpoints support pagination | Default 20–100 rows per page |

### 5.2 Security

| ID | Requirement |
| --- | --- |
| NFR-SEC-01 | Passwords are hashed with a salted adaptive algorithm; plaintext is never persisted or logged. |
| NFR-SEC-02 | Every mutating route requires a valid JWT and an authorized role. |
| NFR-SEC-03 | Resource ownership is checked for company jobs, student applications and resumes. |
| NFR-SEC-04 | Login does not reveal whether an email exists. |
| NFR-SEC-05 | Uploads are extension- and size-restricted and stored with generated names. |
| NFR-SEC-06 | Secrets are supplied through environment variables and excluded from version control. |
| NFR-SEC-07 | SQL access uses parameterized ORM queries. |
| NFR-SEC-08 | CORS is restricted to configured origins. |

### 5.3 Reliability

| ID | Requirement |
| --- | --- |
| NFR-REL-01 | Invalid requests return structured errors and never leave partial writes; failed requests roll back. |
| NFR-REL-02 | Database uniqueness constraints protect duplicates even under concurrent submissions. |
| NFR-REL-03 | The API exposes `/api/health` for liveness checks. |
| NFR-REL-04 | Placement records stay consistent with application status transitions. |

### 5.4 Usability

| ID | Requirement |
| --- | --- |
| NFR-USE-01 | A first-time student can find an eligible role and apply in under three minutes without training. |
| NFR-USE-02 | Rejection reasons name the criterion, required value and actual value. |
| NFR-USE-03 | Every list view has a clear empty state and a recovery action. |
| NFR-USE-04 | Forms show field-level validation messages before or immediately after submission. |

### 5.5 Maintainability

| ID | Requirement |
| --- | --- |
| NFR-MNT-01 | Backend organized by API, model, service and utility layers; frontend by page, feature component and shared UI. |
| NFR-MNT-02 | Eligibility logic isolated in a pure service reusable by API, seed and tests. |
| NFR-MNT-03 | Domain enums centralised in `app/constants.py`. |
| NFR-MNT-04 | Schema changes delivered as Alembic revisions. |
| NFR-MNT-05 | Automated tests cover happy paths, authorization and validation failures. |

### 5.6 Portability and compatibility

| ID | Requirement |
| --- | --- |
| NFR-POR-01 | Backend runs on Python 3.11+ on macOS and Linux. |
| NFR-POR-02 | MySQL is the production database; SQLite is supported for tests and demos. |
| NFR-POR-03 | Frontend builds to static assets deployable on any HTTP server. |
| NFR-POR-04 | The UI supports current versions of Chrome, Edge, Firefox and Safari. |

### 5.7 Scalability

| ID | Requirement |
| --- | --- |
| NFR-SCA-01 | Stateless API instances can be replicated behind a load balancer. |
| NFR-SCA-02 | Collections paginate and indexed filters keep queries bounded. |
| NFR-SCA-03 | Resume storage can be replaced by object storage without schema change beyond the path column. |

---

## 6. Data requirements

### 6.1 Entities

| Entity | Key attributes |
| --- | --- |
| User | email, password hash, role, full name, phone, active flag, last login |
| Student | user, enrollment number, department, CGPA, backlogs, graduation year, skills, resume |
| Company | user, name, industry, description, website, contact details, location, recruitment status |
| JobOpportunity | company, title, description, responsibilities, type, mode, location, package, openings, deadline, status |
| EligibilityCriteria | job, minimum CGPA, maximum backlogs, allowed branches, graduation year, resume requirement, notes |
| Application | job, student, status, cover note, recruiter note, applied time, status-updated time |
| PlacementResult | student, company, job, role title, package, location, offer date, publication flag, notes |

### 6.2 Retention and integrity

- Records persist for the season and remain available for reporting.
- Deleting a user cascades to the student or company profile; deleting a student cascades to applications and placements; deleting a company cascades to its jobs, applications and placements.
- Deleting a job cascades to its applications, eligibility criteria and placements.
- Unique constraints prevent duplicate applications and duplicate placements per student and job.

### 6.3 Privacy

- Students see only their own application records and profile.
- Companies see only students who applied to their jobs.
- Resume downloads are authorization-checked on every request.
- Demo data is fictional.

---

## 7. Traceability matrix

| Requirement group | Implementation | Tests |
| --- | --- | --- |
| FR-AUTH-01…08 | `app/api/auth.py`, `utils/auth.py`, `components/routing/ProtectedRoute.jsx` | `test_auth.py`, `test_authorization.py` |
| FR-STU-01…08 | `app/api/students.py`, `models/student.py`, `pages/Students.jsx`, `pages/Profile.jsx` | `test_students.py`, `test_authorization.py` |
| FR-COM-01…06 | `app/api/companies.py`, `models/company.py`, `pages/Companies.jsx`, `pages/CompanyProfile.jsx` | `test_companies_jobs.py`, `test_authorization.py` |
| FR-JOB-01…08 | `app/api/jobs.py`, `models/job.py`, `models/eligibility.py`, `pages/Jobs.jsx` | `test_companies_jobs.py`, `test_authorization.py` |
| FR-ELI-01…07 | `app/services/eligibility.py`, `app/api/eligibility.py`, `pages/Eligibility.jsx` | `test_eligibility.py`, `test_applications.py` |
| FR-APP-01…09 | `app/api/applications.py`, `models/application.py`, `pages/Applications.jsx` | `test_applications.py`, `test_integration.py` |
| FR-PLA-01…06 | `app/api/placements.py`, `models/placement.py`, `pages/Placements.jsx` | `test_applications.py`, `test_integration.py` |
| FR-ANA-01…06 | `app/api/analytics.py`, dashboards, `pages/Reports.jsx` | `test_authorization.py`, `test_integration.py` |
| FR-UX-01…06 | `components/ui`, `components/layout`, pages | Manual browser verification |

---

## 8. Assumptions, dependencies and limitations

1. Email notifications and password reset by email are not implemented; passwords can be changed from the profile.
2. The system manages one season at a time; historical seasons can be filtered by offer year but there is no explicit season entity.
3. A student may hold multiple offers; the profile highlights the most recent one.
4. Eligible-branch criteria are stored as JSON because MySQL arrays are not native; the API validates values against the department enum.
5. The frontend stores JWTs in `localStorage`; a hardened deployment should move to `HttpOnly` cookies.
6. Live MySQL integration depends on a running database service; the migration is validated against the MySQL dialect and the test suite uses SQLite.
7. Reporting is computed on request; at very large scale it should move to materialized aggregates.
8. File storage is local; multi-instance deployments require shared storage or object storage.

---

## 9. Approval

| Role | Name | Decision |
| --- | --- | --- |
| Product owner (placement cell) | Dr. Meera Krishnan | Approved for evaluation |
| Engineering lead | Project team | Approved |
| Quality lead | Project team | Approved |

*This document is version-controlled with the source. Changes require a pull request and an update to the traceability matrix.*
