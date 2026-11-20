# API Documentation — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-API-001 |
| Version | 1.0 |
| Base URL (development) | `http://127.0.0.1:5001/api` |
| Base URL (via Vite) | `http://127.0.0.1:5173/api` |
| Content type | `application/json` (uploads use `multipart/form-data`) |
| Authentication | `Authorization: Bearer <access_token>` |
| API style | REST, stateless, JWT |

---

## 1. Conventions

### 1.1 Success envelope

```json
{
  "success": true,
  "data": {},
  "meta": {}
}
```

`meta` is present on paginated collections and a few enriched endpoints; otherwise it is omitted.

### 1.2 Error envelope

```json
{
  "success": false,
  "error": {
    "code": "validation_error",
    "message": "email is required.",
    "details": { "email": "This field is required." }
  }
}
```

`details` is optional and may contain field errors, rejection reasons or check results.

### 1.3 Pagination

Collection endpoints accept:

| Parameter | Default | Bounds | Meaning |
| --- | --- | --- | --- |
| `page` | `1` | ≥ 1 | 1-based page number |
| `per_page` | `50` (jobs: `100`) | 1–200 | Rows per page |

Response metadata:

```json
{
  "meta": { "page": 1, "per_page": 50, "total": 14, "pages": 1 }
}
```

### 1.4 Dates and numbers

- Timestamps are ISO-8601 UTC strings such as `2026-11-19T07:27:21Z`.
- Dates are `YYYY-MM-DD`.
- Monetary values are LPA (lakhs per annum) as JSON numbers.
- CGPA is a JSON number with two decimals.

### 1.5 Authentication

Obtain a token from `POST /api/auth/login` or `POST /api/auth/register`, then send it on every protected request:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Tokens expire after `JWT_EXPIRES_HOURS` (default 8). Expired tokens return `401 token_expired`.

### 1.6 Role matrix

| Capability | Admin | Student | Company |
| --- | --- | --- | --- |
| Read/update own account | ✅ | ✅ | ✅ |
| List/create/edit/delete students | ✅ | — | — |
| Read/update own student profile | — | ✅ | — |
| List companies | ✅ | ✅ | ✅ |
| Create/edit/delete companies | ✅ | — | — |
| Read/update own company | — | — | ✅ |
| List jobs | ✅ | ✅ (non-draft) | ✅ (own) |
| Create/edit/delete jobs | ✅ any | — | ✅ own |
| Evaluate any student | ✅ | — | ✅ own jobs |
| Evaluate self | — | ✅ | — |
| Apply to jobs | — | ✅ | — |
| List applications | ✅ all | ✅ own | ✅ own jobs |
| Change application status | ✅ | — | ✅ own jobs |
| Withdraw application | ✅ | ✅ own, early stages | ✅ own jobs |
| Manage placements | ✅ | — | — |
| View placements | ✅ all | ✅ published | ✅ own |
| Dashboards | ✅ admin | ✅ student | ✅ company |
| Reports | ✅ | — | — |

The API is the security boundary. Frontend route guards only improve navigation.

---

## 2. Endpoint index

| Method | Path | Roles | Purpose |
| --- | --- | --- | --- |
| GET | `/api/health` | Public | Liveness check |
| GET | `/api/meta` | Public | Enumerations for forms and filters |
| POST | `/api/auth/register` | Public | Register a student or company |
| POST | `/api/auth/login` | Public | Authenticate and receive a JWT |
| GET | `/api/auth/me` | Authenticated | Current account |
| PUT | `/api/auth/me` | Authenticated | Update name and phone |
| POST | `/api/auth/change-password` | Authenticated | Change password |
| POST | `/api/auth/logout` | Authenticated | Explicit sign-out |
| GET | `/api/students` | Admin | List and filter students |
| POST | `/api/students` | Admin | Create a student |
| GET | `/api/students/me` | Student | Own profile |
| PUT | `/api/students/me` | Student | Update own profile |
| POST | `/api/students/me/resume` | Student | Upload or replace resume |
| GET | `/api/students/{id}` | Admin, Student (own), Company (applicant) | Student detail |
| PUT | `/api/students/{id}` | Admin | Update a student |
| DELETE | `/api/students/{id}` | Admin | Delete a student |
| GET | `/api/students/{id}/resume` | Admin, Student (own), Company (applicant) | Download resume |
| GET | `/api/companies` | Authenticated | List and filter companies |
| POST | `/api/companies` | Admin | Create a company |
| GET | `/api/companies/me` | Company | Own company |
| PUT | `/api/companies/me` | Company | Update own company |
| GET | `/api/companies/{id}` | Authenticated | Company detail |
| PUT | `/api/companies/{id}` | Admin, Company (own) | Update a company |
| DELETE | `/api/companies/{id}` | Admin | Delete a company |
| GET | `/api/jobs` | Authenticated | List and filter opportunities |
| POST | `/api/jobs` | Admin, Company | Create an opportunity |
| GET | `/api/jobs/{id}` | Authenticated | Opportunity detail |
| PUT | `/api/jobs/{id}` | Admin, Company (own) | Update an opportunity |
| DELETE | `/api/jobs/{id}` | Admin, Company (own) | Delete an opportunity |
| GET | `/api/jobs/{id}/applicants` | Admin, Company (own) | Applicants for a role |
| GET | `/api/jobs/{id}/eligible-students` | Admin, Company (own) | Eligibility for every student |
| GET | `/api/jobs/{id}/stats` | Admin, Company (own) | Pipeline counts |
| GET | `/api/eligibility/me` | Student | Evaluate self against a job |
| POST | `/api/eligibility/check` | Admin, Company | Evaluate one or all students |
| GET | `/api/eligibility/job/{id}` | Authenticated | Eligibility for a role |
| POST | `/api/applications` | Student | Apply to a job |
| GET | `/api/applications` | Authenticated | List applications |
| GET | `/api/applications/{id}` | Owner, company, admin | Application detail |
| PATCH | `/api/applications/{id}/status` | Admin, Company (own) | Change stage |
| DELETE | `/api/applications/{id}` | Student (own, early), Company (own), Admin | Withdraw/delete |
| GET | `/api/placements` | Authenticated | List placement results |
| POST | `/api/placements` | Admin | Create a placement |
| GET | `/api/placements/{id}` | Authenticated | Placement detail |
| PUT | `/api/placements/{id}` | Admin | Update a placement |
| DELETE | `/api/placements/{id}` | Admin | Delete a placement |
| GET | `/api/analytics/admin` | Admin | Admin dashboard |
| GET | `/api/analytics/student` | Student | Student dashboard |
| GET | `/api/analytics/company` | Company | Company dashboard |
| GET | `/api/analytics/reports` | Admin | Season report |

---

## 3. System

### 3.1 Health

```http
GET /api/health
```

**200**

```json
{ "success": true, "data": { "status": "ok", "service": "campushire-api" } }
```

### 3.2 Reference data

```http
GET /api/meta
```

**200**

```json
{
  "success": true,
  "data": {
    "departments": [
      "Computer Science",
      "Information Technology",
      "Electronics & Communication",
      "Electrical Engineering",
      "Mechanical Engineering",
      "Civil Engineering"
    ],
    "graduation_years": [2025, 2026, 2027, 2028],
    "application_statuses": ["Applied", "Under Review", "Shortlisted", "Interview", "Selected", "Rejected"],
    "job_statuses": ["Open", "Closed", "Draft"],
    "job_types": ["Full-time", "Internship"],
    "work_modes": ["On-campus", "Hybrid", "Remote"],
    "recruitment_statuses": ["Actively Hiring", "Paused", "Completed"]
  }
}
```

---

## 4. Authentication

### 4.1 Register

```http
POST /api/auth/register
Content-Type: application/json
```

**Student body**

```json
{
  "role": "student",
  "full_name": "Aarav Mehta",
  "email": "aarav@student.college.edu",
  "password": "Student@123",
  "phone": "+91 98765 43210",
  "enrollment_no": "CS21B001",
  "department": "Computer Science",
  "cgpa": 8.9,
  "backlogs": 0,
  "graduation_year": 2026,
  "skills": ["Python", "React"]
}
```

**Company body**

```json
{
  "role": "company",
  "full_name": "Priya Raman",
  "email": "talent@technova.com",
  "password": "Company@123",
  "phone": "+91 80 4000 1000",
  "company_name": "Technova Systems",
  "industry": "Software Product",
  "location": "Bengaluru, Karnataka",
  "website": "https://technova.example",
  "description": "Developer productivity platforms."
}
```

**201**

```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOi...",
    "token_type": "Bearer",
    "user": {
      "id": 15,
      "email": "aarav@student.college.edu",
      "role": "student",
      "full_name": "Aarav Mehta",
      "phone": "+91 98765 43210",
      "is_active": true,
      "last_login_at": null,
      "created_at": "2026-11-19T08:00:00Z"
    }
  }
}
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 409 | `email_taken` | Email already registered |
| 409 | `enrollment_taken` | Enrollment number already registered |
| 409 | `company_taken` | Company name already exists |
| 422 | `validation_error` | Missing or invalid field; admin role requested |

### 4.2 Login

```http
POST /api/auth/login
```

```json
{ "email": "admin@campushire.edu", "password": "Admin@123" }
```

**200** returns the same shape as registration. `last_login_at` is updated.

| Status | Code | When |
| --- | --- | --- |
| 401 | `invalid_credentials` | Unknown email or wrong password |
| 403 | `account_inactive` | Account deactivated |
| 422 | `validation_error` | Missing or malformed email/password |

### 4.3 Current account

```http
GET /api/auth/me
Authorization: Bearer <token>
```

Returns the user and, for students or companies, the nested `profile`.

### 4.4 Update account

```http
PUT /api/auth/me
```

```json
{ "full_name": "Dr. Meera Krishnan", "phone": "+91 98450 11223" }
```

### 4.5 Change password

```http
POST /api/auth/change-password
```

```json
{ "current_password": "Admin@123", "new_password": "NewPass@2026" }
```

**200**

```json
{ "success": true, "data": { "message": "Password updated successfully." } }
```

**Errors:** `400 invalid_password` when the current password is wrong; `422 validation_error` when the new password is weak.

### 4.6 Logout

```http
POST /api/auth/logout
```

Returns a confirmation. The client deletes the token; the server keeps no session.

---

## 5. Students

### 5.1 List students (admin)

```http
GET /api/students?q=aarav&department=Computer%20Science&graduation_year=2026&placed=false&page=1&per_page=20
```

| Query | Type | Meaning |
| --- | --- | --- |
| `q` | string | Matches name, email or enrollment number |
| `department` | enum | Exact department |
| `graduation_year` | int | Exact batch |
| `placed` | `true`/`false` | Has a placement |
| `job_id` | int | Adds an `eligibility` object per student |
| `page`, `per_page` | int | Pagination |

**200**

```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "user_id": 2,
      "enrollment_no": "CS21B001",
      "name": "Aarav Mehta",
      "email": "aarav.mehta@student.campushire.edu",
      "phone": "+91 98450 11001",
      "department": "Computer Science",
      "cgpa": 8.9,
      "backlogs": 0,
      "graduation_year": 2026,
      "skills": ["Python", "React", "SQL", "Docker"],
      "bio": "Full-stack developer with a focus on clean APIs.",
      "linkedin_url": null,
      "has_resume": true,
      "resume_filename": "aarav-mehta-resume.pdf",
      "resume_uploaded_at": "2026-08-02T09:10:00Z",
      "is_placed": true,
      "placement": {
        "id": 1,
        "student_id": 1,
        "company_id": 1,
        "job_id": 1,
        "role_title": "Software Engineer",
        "package_lpa": 18.0,
        "location": "Bengaluru",
        "offer_date": "2026-08-23",
        "is_published": true,
        "notes": null,
        "student": { "id": 1, "name": "Aarav Mehta", "email": "aarav.mehta@student.campushire.edu", "enrollment_no": "CS21B001", "department": "Computer Science", "graduation_year": 2026 },
        "company": { "id": 1, "name": "Technova Systems", "industry": "Software Product" },
        "job": { "id": 1, "title": "Software Engineer" },
        "created_at": "2026-08-23T10:00:00Z"
      },
      "created_at": "2026-07-01T06:00:00Z",
      "updated_at": "2026-11-01T06:00:00Z",
      "application_count": 3
    }
  ],
  "meta": { "page": 1, "per_page": 20, "total": 1, "pages": 1 }
}
```

### 5.2 Create student (admin)

```http
POST /api/students
```

```json
{
  "full_name": "Test Student",
  "email": "test.student@campushire.edu",
  "enrollment_no": "TEST999",
  "phone": "+91 90000 00009",
  "department": "Computer Science",
  "graduation_year": 2026,
  "cgpa": 7.5,
  "backlogs": 0,
  "skills": ["Testing", "SQL"],
  "password": "Optional@123"
}
```

If `password` is omitted, the temporary password is `Student@123`. **201** returns the student with `application_count: 0`.

### 5.3 Own profile (student)

```http
GET /api/students/me
```

Adds `profile_completion` (0–100) to the student object.

### 5.4 Update own profile (student)

```http
PUT /api/students/me
```

```json
{
  "full_name": "Aarav Mehta",
  "phone": "+91 98450 11001",
  "cgpa": 8.95,
  "backlogs": 0,
  "skills": ["Python", "React", "SQL", "Docker", "AWS"],
  "bio": "Full-stack developer focused on reliable APIs.",
  "linkedin_url": "https://linkedin.com/in/aaravmehta"
}
```

All fields are optional; only supplied fields change. Department, CGPA, backlogs and graduation year are validated.

### 5.5 Student detail

```http
GET /api/students/{id}
```

- Admin: any student.
- Student: only self.
- Company: only a student who applied to one of its jobs.

### 5.6 Update student (admin)

```http
PUT /api/students/{id}
```

Accepts the same profile fields plus `full_name` and `email`.

### 5.7 Delete student (admin)

```http
DELETE /api/students/{id}
```

Cascades to the user account, applications and placements, and deletes the resume file if present.

```json
{ "success": true, "data": { "message": "Student record deleted." } }
```

### 5.8 Upload resume (student)

```http
POST /api/students/me/resume
Content-Type: multipart/form-data

resume=@resume.pdf
```

**201**

```json
{
  "success": true,
  "data": {
    "resume_filename": "resume.pdf",
    "resume_uploaded_at": "2026-11-19T08:30:00Z",
    "has_resume": true
  }
}
```

**Errors:** `422 invalid_file_type` (not PDF/DOC/DOCX), `413 file_too_large` (over 5 MB), `422 validation_error` (no file).

### 5.9 Download resume

```http
GET /api/students/{id}/resume
```

Returns the file as an attachment. Authorization matches student detail access. `404 not_found` when no resume exists.

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:5001/api/students/1/resume -o resume.pdf
```

---

## 6. Companies

### 6.1 List companies

```http
GET /api/companies?q=cloud&industry=Cloud&status=Actively%20Hiring&page=1
```

Students and companies receive public fields; admins also receive `job_count`, `open_job_count` and `placement_count`.

### 6.2 Create company (admin)

```http
POST /api/companies
```

```json
{
  "name": "Test Labs",
  "industry": "Software Testing",
  "contact_name": "Ravi Kumar",
  "contact_email": "ravi@testlabs.example",
  "contact_phone": "+91 90000 11111",
  "location": "Pune, Maharashtra",
  "website": "https://testlabs.example",
  "description": "Independent QA and automation studio.",
  "recruitment_status": "Actively Hiring",
  "account_email": "ravi@testlabs.example",
  "password": "Company@123"
}
```

`account_email` is optional. When supplied, a company login is created; otherwise the company exists as a recruiter profile without an account.

### 6.3 Own company (company)

```http
GET /api/companies/me
PUT /api/companies/me
```

Update accepts `name`, `industry`, `description`, `website`, `logo_url`, `contact_name`, `contact_email`, `contact_phone`, `location` and `recruitment_status`.

### 6.4 Company detail, update, delete

```http
GET    /api/companies/{id}
PUT    /api/companies/{id}    # admin, or the owning company
DELETE /api/companies/{id}    # admin only
```

Deleting a company removes its jobs, applications and placements.

---

## 7. Job opportunities

### 7.1 List jobs

```http
GET /api/jobs?q=engineer&status=Open&job_type=Full-time&work_mode=Remote&company_id=1&page=1&per_page=100
```

| Role | Visibility |
| --- | --- |
| Student | All non-Draft jobs |
| Company | Own jobs only |
| Admin | All jobs |

Each item is a job object including `eligibility` and, when requested with `include_company` (always for lists), a nested company summary.

### 7.2 Job detail

```http
GET /api/jobs/{id}
```

For students, the response adds:

```json
{
  "eligibility_result": {
    "eligible": true,
    "reasons": [],
    "checks": [
      { "key": "cgpa", "label": "Minimum CGPA", "required": 7.5, "actual": 8.9, "passed": true, "message": "CGPA 8.90 meets the minimum of 7.50." },
      { "key": "backlogs", "label": "Maximum Backlogs", "required": 0, "actual": 0, "passed": true, "message": "0 backlog(s) within the allowed maximum of 0." },
      { "key": "branch", "label": "Eligible Branch", "required": "All branches", "actual": "Computer Science", "passed": true, "message": "Open to all branches." },
      { "key": "graduation_year", "label": "Graduation Year", "required": 2026, "actual": 2026, "passed": true, "message": "Graduation year 2026 matches the required 2026." }
    ]
  },
  "my_application": { "id": 12, "status": "Under Review" }
}
```

`my_application` is `null` when the student has not applied.

### 7.3 Create job

```http
POST /api/jobs
Authorization: Bearer <admin-or-company>
```

```json
{
  "company_id": 1,
  "title": "QA Automation Engineer",
  "description": "Own end-to-end test automation for our products.",
  "responsibilities": [
    "Design and maintain automated suites",
    "Partner with product teams on quality gates"
  ],
  "job_type": "Full-time",
  "work_mode": "On-campus",
  "location": "Pune, Maharashtra",
  "package_lpa": 8.5,
  "openings": 3,
  "deadline": "2026-12-20T18:00:00",
  "status": "Open",
  "eligibility": {
    "min_cgpa": 7.0,
    "max_backlogs": 0,
    "allowed_branches": ["Computer Science", "Information Technology"],
    "graduation_year": 2026,
    "requires_resume": true,
    "additional_requirements": "Basic knowledge of Selenium or Playwright."
  }
}
```

Companies cannot set `company_id`; their own company is used automatically.

**201** returns the job with `application_count`.

### 7.4 Update job

```http
PUT /api/jobs/{id}
```

Send only the fields to change. Sending `eligibility` replaces the supplied criteria values. Only the owning company or an admin may update.

### 7.5 Delete job

```http
DELETE /api/jobs/{id}
```

Applications and criteria are removed; historical placements keep `job_id: null`.

### 7.6 Applicants

```http
GET /api/jobs/{id}/applicants?status=Shortlisted
```

**200** returns application objects with nested student summaries.

### 7.7 Eligible students

```http
GET /api/jobs/{id}/eligible-students
```

**200**

```json
{
  "success": true,
  "data": [
    {
      "student": { "id": 1, "name": "Aarav Mehta", "department": "Computer Science", "cgpa": 8.9, "backlogs": 0, "graduation_year": 2026, "has_resume": true },
      "eligibility": { "eligible": true, "reasons": [], "checks": [] },
      "has_applied": true
    }
  ],
  "meta": { "total": 14, "eligible": 9, "not_eligible": 5 }
}
```

(The `meta` object also contains the full `job` object.)

### 7.8 Job stats

```http
GET /api/jobs/{id}/stats
```

```json
{
  "success": true,
  "data": {
    "job": { "id": 1, "title": "Software Engineer", "application_count": 3 },
    "by_status": {
      "Applied": 1,
      "Under Review": 1,
      "Shortlisted": 0,
      "Interview": 1,
      "Selected": 0,
      "Rejected": 0
    }
  }
}
```

---

## 8. Eligibility

### 8.1 Evaluate self (student)

```http
GET /api/eligibility/me?job_id=1
```

**200**

```json
{
  "success": true,
  "data": {
    "eligible": false,
    "reasons": ["CGPA 6.70 is below the minimum requirement of 7.50."],
    "checks": [
      { "key": "cgpa", "label": "Minimum CGPA", "required": 7.5, "actual": 6.7, "passed": false, "message": "CGPA 6.70 is below the minimum requirement of 7.50." },
      { "key": "backlogs", "label": "Maximum Backlogs", "required": 1, "actual": 1, "passed": true, "message": "1 backlog(s) within the allowed maximum of 1." }
    ],
    "job": { "id": 1, "title": "Software Engineer", "eligibility": { "min_cgpa": 7.5, "max_backlogs": 1, "allowed_branches": [], "graduation_year": 2026, "requires_resume": false } }
  }
}
```

### 8.2 Evaluate students (admin or company)

```http
POST /api/eligibility/check
```

```json
{ "job_id": 1, "student_id": 7 }
```

- With `student_id`: returns `{ student, eligibility }`.
- Without `student_id`: returns a list of `{ student, eligibility }` for every student.

Companies may only evaluate their own jobs.

### 8.3 Eligibility for a job

```http
GET /api/eligibility/job/{id}
```

- Student: returns their own evaluation object.
- Admin or owning company: returns a list of `{ student, eligibility }` with `meta.eligible` and `meta.total`.

---

## 9. Applications

### 9.1 Apply

```http
POST /api/applications
Authorization: Bearer <student>
```

```json
{ "job_id": 5, "cover_note": "I have shipped two end-to-end design projects." }
```

**201**

```json
{
  "success": true,
  "data": {
    "id": 31,
    "job_id": 5,
    "student_id": 1,
    "status": "Applied",
    "cover_note": "I have shipped two end-to-end design projects.",
    "recruiter_note": null,
    "applied_at": "2026-11-19T09:00:00Z",
    "status_updated_at": "2026-11-19T09:00:00Z",
    "job": { "id": 5, "title": "Product Design Intern", "package_lpa": 4.8, "location": "Remote", "job_type": "Internship", "deadline": "2026-12-01T18:00:00Z" },
    "company": { "id": 1, "name": "Technova Systems", "industry": "Software Product" },
    "student": { "id": 1, "name": "Aarav Mehta", "email": "aarav.mehta@student.campushire.edu", "enrollment_no": "CS21B001", "department": "Computer Science", "cgpa": 8.9, "backlogs": 0, "graduation_year": 2026, "has_resume": true }
  }
}
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 409 | `duplicate_application` | Already applied; `details` contains `application_id` and `status` |
| 409 | `job_closed` | Job status is not Open |
| 409 | `deadline_passed` | Deadline is in the past |
| 403 | `not_eligible` | Eligibility failed; `details.reasons` and `details.checks` |
| 422 | `profile_missing` | Student profile missing |
| 404 | `not_found` | Job does not exist |

### 9.2 List applications

```http
GET /api/applications?status=Shortlisted&job_id=1&department=Computer%20Science&q=aarav&page=1
```

| Query | Roles | Meaning |
| --- | --- | --- |
| `status` | All | Exact application status |
| `job_id` | All | Filter by role |
| `company_id` | Admin | Filter by company |
| `department` | All | Filter by student department |
| `q` | Admin, company | Candidate name or email |
| `page`, `per_page` | All | Pagination |

Students receive only their own applications and no nested student object. Admins and companies receive candidate summaries.

### 9.3 Application detail

```http
GET /api/applications/{id}
```

Allowed for the owning student, the company that owns the job, and admins.

### 9.4 Change status

```http
PATCH /api/applications/{id}/status
Authorization: Bearer <admin-or-company>
```

```json
{
  "status": "Selected",
  "recruiter_note": "Strong portfolio and excellent system design round."
}
```

Allowed statuses: `Applied`, `Under Review`, `Shortlisted`, `Interview`, `Selected`, `Rejected`.

**200** returns the application plus `placement`:

```json
{
  "success": true,
  "data": {
    "id": 31,
    "status": "Selected",
    "placement": {
      "id": 9,
      "student_id": 1,
      "company_id": 1,
      "job_id": 5,
      "role_title": "Product Design Intern",
      "package_lpa": 4.8,
      "location": "Remote",
      "offer_date": "2026-11-19",
      "is_published": true,
      "notes": "Generated when application #31 was marked Selected."
    }
  }
}
```

- First transition to `Selected` creates a placement if none exists.
- Leaving `Selected` deletes the placement for that student and job.
- `placement` is `null` for other statuses and for existing placements that were not newly created.

**Errors:** `403 forbidden` (not the owning company), `404 not_found`, `422 validation_error` (invalid status).

### 9.5 Withdraw or delete

```http
DELETE /api/applications/{id}
```

- Student: own application, only while `Applied` or `Under Review`; otherwise `409 withdraw_not_allowed`.
- Company: only applications to its own jobs.
- Admin: any application.

```json
{ "success": true, "data": { "message": "Application withdrawn." } }
```

---

## 10. Placements

### 10.1 List placements

```http
GET /api/placements?company_id=1&department=Computer%20Science&year=2026&page=1&per_page=50
```

| Role | Visibility |
| --- | --- |
| Student | Published records only |
| Company | Records attributed to the company |
| Admin | All records |

Each record includes nested `student`, `company` and `job` summaries (see section 5.1 for the shape).

### 10.2 Create placement (admin)

```http
POST /api/placements
```

```json
{
  "student_id": 7,
  "job_id": 1,
  "offer_date": "2026-11-19",
  "is_published": true,
  "notes": "Off-campus offer approved by the placement cell."
}
```

When `job_id` is supplied, `company_id`, `role_title`, `package_lpa` and `location` default from the job. Without a job, supply `company_id`, `role_title` and `package_lpa`.

**Errors:** `409 duplicate_placement` for the same student and job; `404 not_found` for missing student, company or job.

### 10.3 Placement detail

```http
GET /api/placements/{id}
```

Students cannot read unpublished records; companies cannot read other companies' records.

### 10.4 Update placement (admin)

```http
PUT /api/placements/{id}
```

Accepts `role_title`, `package_lpa`, `location`, `offer_date`, `is_published`, `notes` and `company_id`.

### 10.5 Delete placement (admin)

```http
DELETE /api/placements/{id}
```

```json
{ "success": true, "data": { "message": "Placement record deleted." } }
```

---

## 11. Analytics

### 11.1 Admin dashboard

```http
GET /api/analytics/admin
```

```json
{
  "success": true,
  "data": {
    "stats": {
      "total_students": 14,
      "placed_students": 8,
      "placement_rate": 57.1,
      "total_offers": 8,
      "average_package": 12.3,
      "highest_package": 18.0,
      "total_companies": 8,
      "active_jobs": 12,
      "total_applications": 30,
      "offers_accepted": 8
    },
    "applications_by_status": [
      { "status": "Applied", "count": 9 },
      { "status": "Under Review", "count": 4 },
      { "status": "Shortlisted", "count": 7 },
      { "status": "Interview", "count": 3 },
      { "status": "Selected", "count": 4 },
      { "status": "Rejected", "count": 3 }
    ],
    "department_placements": [
      { "department": "Computer Science", "total": 5, "placed": 3, "rate": 60.0 }
    ],
    "monthly_placements": [
      { "key": "2026-04", "label": "Apr 26", "count": 0 },
      { "key": "2026-11", "label": "Nov 26", "count": 2 }
    ],
    "top_recruiters": [
      { "id": 1, "name": "Technova Systems", "industry": "Software Product", "offers": 1, "avg_package": 18.0, "top_package": 18.0 }
    ],
    "recent_applications": []
  }
}
```

### 11.2 Student dashboard

```http
GET /api/analytics/student
```

```json
{
  "success": true,
  "data": {
    "profile_completion": 100,
    "stats": {
      "applications": 3,
      "in_progress": 2,
      "interviews": 1,
      "offers": 1,
      "eligible_jobs": 10,
      "open_jobs": 12
    },
    "applications_by_status": [],
    "recent_applications": [],
    "recommended_jobs": [],
    "placement": {}
  }
}
```

`recommended_jobs` contains up to four eligible roles, each with `eligibility_result`.

### 11.3 Company dashboard

```http
GET /api/analytics/company
```

```json
{
  "success": true,
  "data": {
    "stats": {
      "total_jobs": 4,
      "open_jobs": 3,
      "total_applications": 5,
      "shortlisted": 0,
      "interviews": 1,
      "selected": 1,
      "offers": 1,
      "average_package": 18.0
    },
    "funnel": [],
    "recent_applications": [],
    "jobs": []
  }
}
```

### 11.4 Reports

```http
GET /api/analytics/reports?year=2026
```

```json
{
  "success": true,
  "data": {
    "summary": {
      "total_offers": 8,
      "students_placed": 8,
      "average_package": 12.3,
      "highest_package": 18.0,
      "median_package": 12.0
    },
    "package_bands": [
      { "band": "12–20 LPA", "count": 6 },
      { "band": "6–12 LPA", "count": 2 }
    ],
    "departments": [
      { "department": "Computer Science", "eligible_students": 5, "placed": 3, "rate": 60.0, "avg_package": 14.8 }
    ],
    "companies": [
      { "company": "CloudSphere Technologies", "offers": 2, "avg_package": 15.0, "top_package": 16.0 }
    ],
    "placements": []
  }
}
```

---

## 12. Error catalogue

| HTTP | Code | Meaning | Typical cause |
| --- | --- | --- | --- |
| 400 | `bad_request` | Generic client error | Malformed request |
| 400 | `invalid_password` | Current password wrong | Change-password flow |
| 401 | `invalid_credentials` | Login failed | Unknown email or wrong password |
| 401 | `authorization_required` | No token | Missing `Authorization` header |
| 401 | `token_expired` | Token expired | Session older than the configured lifetime |
| 401 | `invalid_token` | Signature or format invalid | Tampered or malformed token |
| 401 | `unauthorized` | Identity no longer valid | Deleted account |
| 403 | `forbidden` | Role or ownership violation | Wrong role, other company's job |
| 403 | `account_inactive` | Deactivated account | Admin disabled the user |
| 403 | `not_eligible` | Eligibility failed | CGPA, backlogs, branch or resume |
| 404 | `not_found` | Resource missing | Deleted or unknown ID |
| 405 | `method_not_allowed` | Wrong HTTP method | Using PUT on a POST route |
| 409 | `email_taken` | Duplicate email | Registration or admin create |
| 409 | `enrollment_taken` | Duplicate enrollment | Registration or admin create |
| 409 | `company_taken` | Duplicate company name | Registration or admin create |
| 409 | `duplicate_application` | Already applied | Repeat apply |
| 409 | `job_closed` | Not accepting applications | Status not Open |
| 409 | `deadline_passed` | Deadline elapsed | Late apply |
| 409 | `withdraw_not_allowed` | Stage too advanced | Withdraw after shortlisting |
| 409 | `duplicate_placement` | Placement exists | Manual duplicate |
| 413 | `file_too_large` | Upload exceeds limit | Resume over 5 MB |
| 422 | `validation_error` | Invalid input | Missing field, bad enum, bad date |
| 422 | `invalid_file_type` | Disallowed extension | Resume not PDF/DOC/DOCX |
| 422 | `profile_missing` | No student profile | Apply before profile exists |
| 500 | `database_error` | Database failure | Constraint or connectivity issue |
| 500 | `internal_error` | Unexpected failure | Unhandled exception |

All errors use the same envelope and include a stable `code`.

---

## 13. cURL walkthrough

```bash
BASE=http://127.0.0.1:5001/api

# 1. Login as admin
TOKEN=$(curl -s -X POST $BASE/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@campushire.edu","password":"Admin@123"}' \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])')

# 2. Dashboard
curl -s $BASE/analytics/admin -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

# 3. List students with filters
curl -s "$BASE/students?department=Computer%20Science&placed=true" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

# 4. Login as student
STUDENT=$(curl -s -X POST $BASE/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"aarav.mehta@student.campushire.edu","password":"Student@123"}' \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])')

# 5. Apply to an open role
curl -s -X POST $BASE/applications \
  -H "Authorization: Bearer $STUDENT" \
  -H "Content-Type: application/json" \
  -d '{"job_id":5,"cover_note":"Excited about this role."}' | python3 -m json.tool

# 6. Change status as admin
curl -s -X PATCH $BASE/applications/31/status \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"Selected","recruiter_note":"Offer extended."}' | python3 -m json.tool
```

---

## 14. Versioning and compatibility

- The API is versionless at `/api` for this academic release.
- Additive fields are backward compatible; clients must ignore unknown keys.
- Breaking changes require a new path prefix (`/api/v2`) or a coordinated frontend release.
- Machine-readable error codes are part of the contract and should not change silently.
