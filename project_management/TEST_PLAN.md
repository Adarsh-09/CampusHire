# Test Plan and Results — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-TEST-001 |
| Version | 1.0 |
| Test framework | pytest 8.3 + pytest-cov 6.0 |
| Application under test | CampusHire v1.0 |
| Test database | In-memory SQLite (`TestConfig`) |
| Last execution | 19 November 2026 |
| Result | **97 passed, 0 failed** |

---

## 1. Objectives

1. Verify every functional requirement in the SRS at the API and domain level.
2. Prove that authorization cannot be bypassed by calling endpoints directly.
3. Confirm business rules: eligibility, duplicate prevention, deadlines, status workflow and automatic placements.
4. Protect data integrity under invalid input.
5. Provide repeatable evidence for evaluation and regression.

---

## 2. Scope

### 2.1 In scope

- Authentication, registration, token handling and password change.
- Role-based authorization and resource ownership.
- Student profile CRUD, resume upload/download and profile completion.
- Company CRUD and self-service profile updates.
- Job CRUD, visibility rules, eligibility criteria validation and applicant views.
- Eligibility engine across every criterion and combination.
- Application submission, duplicate/deadline/eligibility guards, status transitions, withdrawal and placement generation.
- Placement visibility rules.
- Cross-module end-to-end workflow.

### 2.2 Out of scope

- Browser automation (Playwright/Cypress); UI flows were verified manually.
- Load and stress testing.
- Penetration testing.
- MySQL-specific execution in CI; the suite uses SQLite for speed, with MySQL DDL validation performed separately.
- Email delivery, since the product does not send email.

---

## 3. Test strategy

```mermaid
flowchart TB
    E2E["Manual end-to-end<br/>three roles, real browser"]
    API["API integration tests<br/>Flask test client + SQLite"]
    UNIT["Unit tests<br/>pure eligibility engine"]
    STATIC["Static checks<br/>production build, migration DDL"]

    UNIT --> API --> E2E
    STATIC --> E2E
```

| Level | What | Tooling | Count |
| --- | --- | --- | --- |
| Unit | Eligibility rules with model-like objects and dicts | pytest | 13 |
| API integration | Endpoints, validation, RBAC, workflow | pytest + Flask test client | 83 executed cases |
| Build/static | Frontend production build, migration generation | Vite, Alembic | 2 checks |
| Manual UI | Role journeys, CRUD, charts, errors | In-app browser | 1 script |

### 3.1 Test environment

`TestConfig` in `backend/app/config.py`:

| Setting | Value |
| --- | --- |
| Database | `sqlite://` in-memory |
| JWT lifetime | 1 hour |
| Upload folder | `backend/tests/_uploads` |
| Debug/testing | `TESTING = True` (unexpected exceptions re-raised) |

Each test module uses fixtures from `tests/conftest.py` to build a fresh schema and seed minimal data. No external service is required.

### 3.2 Fixtures

| Fixture | Purpose |
| --- | --- |
| `app` | Application factory with `TestConfig` |
| `client` | Flask test client |
| `admin_headers`, `student_headers`, `company_headers` | Bearer tokens per role |
| `student_token`, `company_token`, `other_company_token` | Alternate identities for ownership tests |
| `job_id` | Open job with criteria |
| `resume_file` | Valid PDF upload |
| `student_headers` etc. | Reused across modules |

---

## 4. Test inventory

| File | Focus | Test functions | Executed cases |
| --- | --- | --- | --- |
| `tests/test_auth.py` | Registration, login, tokens, password, account state | 17 | 17 |
| `tests/test_students.py` | Student CRUD, self-service, resumes, profile completion | 13 | 13 |
| `tests/test_companies_jobs.py` | Company and job CRUD, criteria validation, visibility | 15 | 15 |
| `tests/test_eligibility.py` | Pure eligibility rules | 13 | 13 |
| `tests/test_applications.py` | Apply guards, listing scope, status workflow, withdrawal | 16 | 16 |
| `tests/test_authorization.py` | Authentication required, role denial, ownership | 14 | 22 |
| `tests/test_integration.py` | Full season workflow | 1 | 1 |
| **Total** | | **89** | **97** |

The authorization module uses parametrization over multiple endpoint/method pairs, which expands 14 functions into 22 executed cases.

---

## 5. Detailed test cases

### 5.1 Authentication (`test_auth.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-AUTH-01 | Student registration | `201`, token, student profile, hashed password |
| TC-AUTH-02 | Duplicate email | `409 email_taken` |
| TC-AUTH-03 | Duplicate enrollment | `409 enrollment_taken` |
| TC-AUTH-04 | Weak password | `422 validation_error` |
| TC-AUTH-05 | Invalid email | `422 validation_error` |
| TC-AUTH-06 | CGPA outside 0–10 | `422 validation_error` |
| TC-AUTH-07 | Wrong password login | `401 invalid_credentials` |
| TC-AUTH-08 | Unknown email login | Same `401` message as wrong password |
| TC-AUTH-09 | Inactive account login | `403 account_inactive` |
| TC-AUTH-10 | `/auth/me` without token | `401` |
| TC-AUTH-11 | `/auth/me` with token | Current user payload |
| TC-AUTH-12 | Change password with correct current | `200`, new password works |
| TC-AUTH-13 | Change password with wrong current | `400 invalid_password` |
| TC-AUTH-14 | Company registration | `201`, company profile created |
| TC-AUTH-15 | Duplicate company name | `409 company_taken` |
| TC-AUTH-16 | Logout endpoint | `200` confirmation |
| TC-AUTH-17 | Password storage | Hash differs from plaintext and verifies |

### 5.2 Students (`test_students.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-STU-01 | Admin lists students | Paginated list with stats |
| TC-STU-02 | Student lists all students | `403 forbidden` |
| TC-STU-03 | Admin creates student | `201`, account and profile |
| TC-STU-04 | Admin creates student with invalid CGPA | `422` |
| TC-STU-05 | Student updates own profile | `200`, changes persisted |
| TC-STU-06 | Student updates another student | `403` |
| TC-STU-07 | Profile completion | Percentage between 0 and 100 with expected value |
| TC-STU-08 | Duplicate enrollment on admin create | `409` |
| TC-STU-09 | Admin deletes student | `200`, login no longer works, records removed |
| TC-STU-10 | Student deletes records | `403` |
| TC-STU-11 | Resume upload and download | `201`, download returns original bytes |
| TC-STU-12 | Unsupported resume type | `422 invalid_file_type` |
| TC-STU-13 | Company uploads resume to student endpoint | `403` |

### 5.3 Companies and jobs (`test_companies_jobs.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-COM-01 | Admin creates company with login | `201`, user can authenticate |
| TC-COM-02 | Student creates company | `403` |
| TC-COM-03 | Company updates own profile | `200` |
| TC-COM-04 | Company updates another company | `403` |
| TC-COM-05 | Company creates job with criteria | `201`, criteria stored |
| TC-COM-06 | Negative package | `422` |
| TC-COM-07 | Unknown branch | `422` |
| TC-COM-08 | Missing deadline | `422` |
| TC-COM-09 | Student creates job | `403` |
| TC-JOB-01 | Owner updates and deletes job | `200` |
| TC-JOB-02 | Other company edits job | `403` |
| TC-JOB-03 | Eligible students endpoint | Per-student results with reasons |
| TC-JOB-04 | Other company views eligible students | `403` |
| TC-JOB-05 | Student job list excludes drafts | Draft absent |
| TC-JOB-06 | Student views applicants | `403` |

### 5.4 Eligibility (`test_eligibility.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-ELI-01 | All criteria met | `eligible: true`, all checks pass |
| TC-ELI-02 | Low CGPA | `eligible: false`, exact CGPA reason |
| TC-ELI-03 | Excess backlogs | Rejected with backlog reason |
| TC-ELI-04 | Backlogs exactly at maximum | Eligible (boundary) |
| TC-ELI-05 | Branch not allowed | Rejected with branch reason |
| TC-ELI-06 | Empty branch list | All branches eligible |
| TC-ELI-07 | Wrong graduation year | Rejected |
| TC-ELI-08 | Null graduation year | Any year eligible |
| TC-ELI-09 | Missing resume when required | Rejected |
| TC-ELI-10 | Multiple failures | Every reason reported |
| TC-ELI-11 | Job without criteria | Eligible |
| TC-ELI-12 | Missing student | `eligible: false`, profile reason |
| TC-ELI-13 | Model-like objects | Same result as dicts |

### 5.5 Applications (`test_applications.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-APP-01 | Eligible student applies | `201`, status Applied |
| TC-APP-02 | Duplicate application | `409 duplicate_application` |
| TC-APP-03 | Ineligible student applies | `403 not_eligible` with reasons |
| TC-APP-04 | Apply after deadline | `409 deadline_passed` |
| TC-APP-05 | Apply to closed job | `409 job_closed` |
| TC-APP-06 | Missing `job_id` | `422` |
| TC-APP-07 | Company applicant list scope | Only own jobs |
| TC-APP-08 | Student application list scope | Only own records |
| TC-APP-09 | Company updates status | `200`, status and note persisted |
| TC-APP-10 | Invalid status | `422` |
| TC-APP-11 | Selected creates placement | Placement exists with job data |
| TC-APP-12 | Other company updates application | `403` |
| TC-APP-13 | Student withdraws early application | `200`, record gone |
| TC-APP-14 | Student withdraws after shortlist | `409 withdraw_not_allowed` |
| TC-APP-15 | Admin deletes any application | `200` |
| TC-APP-16 | Unknown application | `404` |

### 5.6 Authorization (`test_authorization.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-AZ-01 | Protected endpoints without token (parametrized) | `401` on each |
| TC-AZ-02 | Malformed token | `401 invalid_token` |
| TC-AZ-03 | Student → admin analytics | `403` |
| TC-AZ-04 | Company → admin analytics | `403` |
| TC-AZ-05 | Student → company analytics | `403` |
| TC-AZ-06 | Admin → student analytics | `403` |
| TC-AZ-07 | Student creates company | `403` |
| TC-AZ-08 | Company creates student | `403` |
| TC-AZ-09 | Company views random student | `403` |
| TC-AZ-10 | Company views applicant profile | `200` |
| TC-AZ-11 | Company creates placement | `403` |
| TC-AZ-12 | Student publishes placement | `403` |
| TC-AZ-13 | Student updates application status | `403` |
| TC-AZ-14 | Student downloads another student's resume | `403` |

### 5.7 End-to-end (`test_integration.py`)

| ID | Case | Expected |
| --- | --- | --- |
| TC-E2E-01 | Full season workflow | Admin creates company and job → student applies → company shortlists and selects → placement generated → analytics reflect the result |

---

## 6. Manual UI acceptance script

Executed against the running Vite dev server and Flask API with seeded SQLite data in a browser.

| # | Step | Result |
| --- | --- | --- |
| UI-01 | Login with placement officer demo button | Dashboard loads: 8/14 placed, 12 active roles, 30 applications, charts render |
| UI-02 | Navigate every admin screen | Students, companies, jobs, eligibility, applications, placements, reports, profile load without console errors |
| UI-03 | Create and delete a student | Toast, row appears, search finds it, delete removes it |
| UI-04 | Create and delete a company | Card appears with zero roles, delete removes it |
| UI-05 | Post and delete a job | Card appears with criteria and deadline, delete removes it |
| UI-06 | Record and delete a placement | Row appears with student, role, package and date; delete removes it |
| UI-07 | Login as student | Dashboard shows offer, 10 eligible roles and 3 applications |
| UI-08 | Open a job and inspect eligibility | Per-criterion checklist with pass state |
| UI-09 | Apply to an eligible job | Success toast; application count and tracker update |
| UI-10 | Login as company | Recruiter dashboard, funnel and opportunities render |
| UI-11 | Update applicant status to Shortlisted | Row updates with toast |
| UI-12 | Move applicant to Selected | Placement auto-created; toast states package |
| UI-13 | Move back to Shortlisted | Auto-created placement removed |
| UI-14 | Company profile page | Details, public preview and save action render |
| UI-15 | Company visits admin route | Redirected to Access restricted |
| UI-16 | Unknown route | Styled 404 page |
| UI-17 | Login demo buttons | Student credentials fill and sign-in succeeds |

---

## 7. Requirement traceability

| Requirement | Test coverage |
| --- | --- |
| FR-AUTH-01…08 | TC-AUTH-01…17, TC-AZ-01…02 |
| FR-STU-01…08 | TC-STU-01…13, TC-AZ-09…10, TC-AZ-14 |
| FR-COM-01…06 | TC-COM-01…04, TC-AZ-07…08 |
| FR-JOB-01…08 | TC-COM-05…09, TC-JOB-01…06, TC-AZ-11…12 |
| FR-ELI-01…07 | TC-ELI-01…13, TC-APP-03 |
| FR-APP-01…09 | TC-APP-01…16, TC-E2E-01 |
| FR-PLA-01…06 | TC-APP-11, TC-E2E-01, UI-06/12/13 |
| FR-ANA-01…06 | TC-E2E-01, UI-01/07/10 |
| FR-UX-01…06 | UI-01…17 |

---

## 8. Execution

### 8.1 Commands

```bash
cd backend

# Full suite
.venv/bin/python -m pytest -q

# Verbose with durations
.venv/bin/python -m pytest -v --durations=10

# Coverage
.venv/bin/python -m pytest --cov=app --cov-report=term-missing

# One module
.venv/bin/python -m pytest tests/test_eligibility.py -q
```

### 8.2 Latest result

```
........................................................................ [ 74%]
.........................                                                [100%]
97 passed in 10.45s
```

Additional checks:

| Check | Command | Result |
| --- | --- | --- |
| Frontend build | `cd frontend && npm run build` | Pass (chunk-size warning only) |
| API health | `curl http://127.0.0.1:5001/api/health` | `200 ok` |
| Migration DDL | `flask --app run:app db upgrade --sql` | MySQL DDL generated successfully |
| SQLite upgrade | `DATABASE_URL=sqlite:///... flask db upgrade` | Schema created |

---

## 9. Entry and exit criteria

### 9.1 Entry

- Requirements baselined in the SRS.
- Application boots with `TestConfig`.
- Database schema available via models and migrations.
- Test fixtures and seed helpers ready.

### 9.2 Exit

- 100% of automated tests pass.
- No open blocker or critical defects.
- Every FR has at least one automated or manual verification.
- Manual UI script completed for all three roles.
- Build and migration checks pass.

---

## 10. Defect management

### 10.1 Severity

| Severity | Definition | Example |
| --- | --- | --- |
| Blocker | Prevents login or data access for all users | API cannot start |
| Critical | Security bypass or data loss | Student reads another student's resume |
| Major | Core flow broken | Cannot apply or status change fails |
| Minor | Incorrect display or non-critical validation gap | Wrong badge colour |
| Trivial | Cosmetic | Spacing inconsistency |

### 10.2 Lifecycle

```mermaid
flowchart LR
    New["New"] --> Triage["Triaged"]
    Triage --> Progress["In Progress"]
    Progress --> Review["In Review"]
    Review --> Verified["Verified"]
    Review --> Reopened["Reopened"]
    Reopened --> Progress
    Verified --> Closed["Closed"]
```

Every defect records environment, steps, expected/actual result, severity, owner and linked requirement.

---

## 11. Known gaps and next tests

| Gap | Planned test |
| --- | --- |
| No automated frontend tests | Add Vitest + React Testing Library for forms and guards |
| No browser automation | Add Playwright journeys for the three roles |
| No load tests | Add Locust scenarios for list and dashboard endpoints |
| No MySQL execution in CI | Add a MySQL service container to the pipeline |
| No concurrency tests | Simulate simultaneous duplicate applications |
| No file-content scanning | Test upload of a renamed non-PDF file |
| Analytics not unit-tested | Snapshot tests for metric calculations with fixed data |

---

## 12. Conclusion

CampusHire meets its v1.0 acceptance criteria. All 97 automated cases pass, the production build succeeds, the migration is valid MySQL DDL, and the principal user journeys were verified in a real browser. Remaining risks are environmental (live MySQL execution) and are documented in [RISK_MANAGEMENT.md](RISK_MANAGEMENT.md); none blocks academic evaluation.
