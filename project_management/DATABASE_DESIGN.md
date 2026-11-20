# Database Design — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-DB-001 |
| Version | 1.0 |
| Database | MySQL 8.0+ (8.4 in Compose) |
| Charset / collation | `utf8mb4` / `utf8mb4_unicode_ci` |
| ORM | SQLAlchemy via Flask-SQLAlchemy |
| Migrations | Alembic via Flask-Migrate |
| Related | [Architecture](SYSTEM_ARCHITECTURE.md) · [API](API_DOCUMENTATION.md) |

---

## 1. Design principles

1. **Normalized to third normal form** for all relational attributes.
2. **Surrogate integer primary keys** for stable joins; natural keys carry unique constraints.
3. **Database-enforced integrity** through foreign keys, check constraints and unique constraints.
4. **Controlled enumerations** stored as short strings and validated in both the API and the database.
5. **JSON only for small ordered lists** (skills, branches, responsibilities) where a join table adds cost without benefit.
6. **Exact decimals** for academic scores and compensation; floats never persist.
7. **UTC timestamps** for all audit fields.
8. **Cascades chosen by ownership**: removing an owner removes dependent records; historical references use `SET NULL`.

---

## 2. Entity-relationship diagram

```mermaid
erDiagram
    USERS {
        int id PK
        varchar_190 email UK
        varchar_255 password_hash
        varchar_20 role
        varchar_120 full_name
        varchar_20 phone
        boolean is_active
        datetime last_login_at
        datetime created_at
        datetime updated_at
    }

    STUDENTS {
        int id PK
        int user_id FK, UK
        varchar_30 enrollment_no UK
        varchar_80 department
        decimal_4_2 cgpa
        int backlogs
        int graduation_year
        json skills
        varchar_500 bio
        varchar_255 linkedin_url
        varchar_255 resume_filename
        varchar_500 resume_path
        datetime resume_uploaded_at
        datetime created_at
        datetime updated_at
    }

    COMPANIES {
        int id PK
        int user_id FK, UK
        varchar_140 name UK
        varchar_100 industry
        text description
        varchar_255 website
        varchar_500 logo_url
        varchar_120 contact_name
        varchar_190 contact_email
        varchar_20 contact_phone
        varchar_120 location
        varchar_30 recruitment_status
        datetime created_at
        datetime updated_at
    }

    JOB_OPPORTUNITIES {
        int id PK
        int company_id FK
        varchar_160 title
        text description
        json responsibilities
        varchar_30 job_type
        varchar_30 work_mode
        varchar_120 location
        decimal_6_2 package_lpa
        int openings
        datetime deadline
        varchar_20 status
        int created_by FK
        datetime created_at
        datetime updated_at
    }

    ELIGIBILITY_CRITERIA {
        int id PK
        int job_id FK, UK
        decimal_4_2 min_cgpa
        int max_backlogs
        json allowed_branches
        int graduation_year
        boolean requires_resume
        text additional_requirements
    }

    APPLICATIONS {
        int id PK
        int job_id FK
        int student_id FK
        varchar_30 status
        varchar_1000 cover_note
        varchar_1000 recruiter_note
        datetime applied_at
        datetime status_updated_at
    }

    PLACEMENT_RESULTS {
        int id PK
        int student_id FK
        int company_id FK
        int job_id FK
        varchar_160 role_title
        decimal_6_2 package_lpa
        varchar_120 location
        date offer_date
        boolean is_published
        varchar_500 notes
        datetime created_at
    }

    USERS ||--o| STUDENTS : "student profile"
    USERS ||--o| COMPANIES : "company profile"
    COMPANIES ||--o{ JOB_OPPORTUNITIES : "posts"
    JOB_OPPORTUNITIES ||--o| ELIGIBILITY_CRITERIA : "defines"
    STUDENTS ||--o{ APPLICATIONS : "submits"
    JOB_OPPORTUNITIES ||--o{ APPLICATIONS : "receives"
    STUDENTS ||--o{ PLACEMENT_RESULTS : "earns"
    COMPANIES ||--o{ PLACEMENT_RESULTS : "offers"
    JOB_OPPORTUNITIES ||--o{ PLACEMENT_RESULTS : "sources"
```

### 2.1 Cardinality summary

| Relationship | Cardinality | Rule |
| --- | --- | --- |
| User → Student | 1 : 0..1 | A student account has exactly one academic profile |
| User → Company | 1 : 0..1 | A company account has exactly one company profile |
| Company → Job | 1 : 0..N | A company may post many roles |
| Job → Eligibility | 1 : 0..1 | Each role has one criteria record |
| Student → Application | 1 : 0..N | A student may apply to many roles |
| Job → Application | 1 : 0..N | A role may receive many applications |
| Student + Job → Application | Unique pair | No duplicate applications |
| Student → Placement | 1 : 0..N | A student may hold multiple offers |
| Company → Placement | 1 : 0..N | A company may extend many offers |
| Student + Job → Placement | Unique pair when job is present | No duplicate offer per role |

---

## 3. Table specifications

### 3.1 `users`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `email` | VARCHAR(190) | No | — | Unique, indexed; stored lowercase by the API |
| `password_hash` | VARCHAR(255) | No | — | PBKDF2 hash |
| `role` | VARCHAR(20) | No | — | `admin`, `student`, `company` |
| `full_name` | VARCHAR(120) | No | — | Display name |
| `phone` | VARCHAR(20) | Yes | NULL | Validated format |
| `is_active` | BOOLEAN | No | TRUE | Deactivated users cannot authenticate |
| `last_login_at` | DATETIME | Yes | NULL | Updated on successful login |
| `created_at` | DATETIME | No | UTC now | Audit |
| `updated_at` | DATETIME | No | UTC now | Audit, auto-updated |

**Constraints:** `ck_users_role`; unique `email`; index `(role, is_active)`.

### 3.2 `students`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `user_id` | INT | No | — | FK → `users.id`, unique, cascade delete |
| `enrollment_no` | VARCHAR(30) | No | — | Unique, indexed |
| `department` | VARCHAR(80) | No | — | One of six departments |
| `cgpa` | DECIMAL(4,2) | No | 0.00 | Check 0–10 |
| `backlogs` | INT | No | 0 | Check ≥ 0 |
| `graduation_year` | INT | No | — | 2025–2028 in the UI |
| `skills` | JSON | No | `[]` | Ordered string list |
| `bio` | VARCHAR(500) | Yes | NULL | Short profile |
| `linkedin_url` | VARCHAR(255) | Yes | NULL | Optional |
| `resume_filename` | VARCHAR(255) | Yes | NULL | Original filename |
| `resume_path` | VARCHAR(500) | Yes | NULL | Absolute server path |
| `resume_uploaded_at` | DATETIME | Yes | NULL | Last upload |
| `created_at` | DATETIME | No | UTC now | Audit |
| `updated_at` | DATETIME | No | UTC now | Audit |

**Constraints:** `ck_students_cgpa`, `ck_students_backlogs`; unique `user_id`, unique `enrollment_no`; index `(department, graduation_year)`.

### 3.3 `companies`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `user_id` | INT | Yes | NULL | FK → `users.id`, unique, cascade delete |
| `name` | VARCHAR(140) | No | — | Unique, indexed |
| `industry` | VARCHAR(100) | No | — | Free text |
| `description` | TEXT | Yes | NULL | Public profile |
| `website` | VARCHAR(255) | Yes | NULL | Optional |
| `logo_url` | VARCHAR(500) | Yes | NULL | Reserved for future use |
| `contact_name` | VARCHAR(120) | No | — | Primary recruiter |
| `contact_email` | VARCHAR(190) | No | — | Contact address |
| `contact_phone` | VARCHAR(20) | Yes | NULL | Optional |
| `location` | VARCHAR(120) | Yes | NULL | Headquarters |
| `recruitment_status` | VARCHAR(30) | No | Actively Hiring | Check enum |
| `created_at` | DATETIME | No | UTC now | Audit |
| `updated_at` | DATETIME | No | UTC now | Audit |

**Constraints:** `ck_companies_status`; unique `name`, unique `user_id`. A company without a login account is allowed (admin-created partner).

### 3.4 `job_opportunities`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `company_id` | INT | No | — | FK → `companies.id`, cascade |
| `title` | VARCHAR(160) | No | — | Role title |
| `description` | TEXT | No | — | Markdown-free text |
| `responsibilities` | JSON | No | `[]` | Ordered bullet list |
| `job_type` | VARCHAR(30) | No | Full-time | Check enum |
| `work_mode` | VARCHAR(30) | No | On-campus | Check enum |
| `location` | VARCHAR(120) | No | — | City or Remote |
| `package_lpa` | DECIMAL(6,2) | No | 0.00 | Check ≥ 0 |
| `openings` | INT | No | 1 | Check > 0 |
| `deadline` | DATETIME | No | — | UTC; indexed |
| `status` | VARCHAR(20) | No | Open | Check enum |
| `created_by` | INT | Yes | NULL | FK → `users.id`, set null |
| `created_at` | DATETIME | No | UTC now | Audit |
| `updated_at` | DATETIME | No | UTC now | Audit |

**Constraints:** `ck_jobs_status`, `ck_jobs_type`, `ck_jobs_work_mode`, `ck_jobs_package`, `ck_jobs_openings`; index `(company_id, status)`, index `deadline`.

A role is effectively open when `status = 'Open'` **and** `deadline >= now`; the API enforces both.

### 3.5 `eligibility_criteria`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `job_id` | INT | No | — | FK → `job_opportunities.id`, unique, cascade |
| `min_cgpa` | DECIMAL(4,2) | No | 0.00 | Check 0–10 |
| `max_backlogs` | INT | No | 0 | Check ≥ 0 |
| `allowed_branches` | JSON | No | `[]` | Empty means all branches |
| `graduation_year` | INT | Yes | NULL | NULL means any year |
| `requires_resume` | BOOLEAN | No | FALSE | Enforced by the engine |
| `additional_requirements` | TEXT | Yes | NULL | Display-only guidance |

### 3.6 `applications`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `job_id` | INT | No | — | FK → `job_opportunities.id`, cascade |
| `student_id` | INT | No | — | FK → `students.id`, cascade |
| `status` | VARCHAR(30) | No | Applied | Check enum |
| `cover_note` | VARCHAR(1000) | Yes | NULL | Student message |
| `recruiter_note` | VARCHAR(1000) | Yes | NULL | Internal note |
| `applied_at` | DATETIME | No | UTC now | Indexed with status |
| `status_updated_at` | DATETIME | No | UTC now | Updated on transitions |

**Constraints:** `ck_applications_status`; unique `(job_id, student_id)`; index `(status, applied_at)`.

Status values: `Applied`, `Under Review`, `Shortlisted`, `Interview`, `Selected`, `Rejected`.

### 3.7 `placement_results`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | INT | No | Auto | Primary key |
| `student_id` | INT | No | — | FK → `students.id`, cascade |
| `company_id` | INT | No | — | FK → `companies.id`, cascade |
| `job_id` | INT | Yes | NULL | FK → `job_opportunities.id`, set null |
| `role_title` | VARCHAR(160) | No | — | Snapshot of the role |
| `package_lpa` | DECIMAL(6,2) | No | 0.00 | Check ≥ 0 |
| `location` | VARCHAR(120) | Yes | NULL | Snapshot |
| `offer_date` | DATE | No | Today | Indexed with company |
| `is_published` | BOOLEAN | No | TRUE | Students see only published records |
| `notes` | VARCHAR(500) | Yes | NULL | Admin notes or generation source |
| `created_at` | DATETIME | No | UTC now | Audit |

**Constraints:** `ck_placements_package`; unique `(student_id, job_id)`; index `(company_id, offer_date)`.

`job_id` is nullable so the placement cell can record an off-campus or historical offer without a matching job. MySQL unique indexes allow multiple NULLs, so such records do not conflict.

---

## 4. Normalization

### 4.1 First normal form (1NF)

- Every column holds an atomic value for its declared type.
- Multi-valued concepts are handled deliberately:
  - `skills`, `allowed_branches` and `responsibilities` are JSON arrays because they are small, ordered, display-only lists read as a whole. They are validated at the API boundary.
  - Applications and placements are separate rows, never comma-separated IDs.

### 4.2 Second normal form (2NF)

- All tables use single-column surrogate keys, so no non-key attribute depends on part of a composite key.
- The only composite unique constraints are business rules (`job_id + student_id`, `student_id + job_id`), not primary keys.

### 4.3 Third normal form (3NF)

- No transitive dependencies:
  - Student academic data lives in `students`, not duplicated in `applications`.
  - Company details live in `companies`, referenced by jobs and placements.
  - Eligibility criteria are separated from jobs into a 1:1 table, so job rows stay focused and criteria can evolve independently.
- Derived values (`is_open`, `is_placed`, placement rate) are computed at read time rather than stored, avoiding update anomalies.
- Placement rows snapshot `role_title`, `package_lpa` and `location` intentionally: these are historical facts that must not change when a job is edited or deleted. This is controlled denormalization, not a normalization violation.

### 4.4 JSON trade-off

| Benefit | Cost | Mitigation |
| --- | --- | --- |
| Simple schema and payloads | Cannot enforce element types in MySQL | API validates strings and allowed branches |
| Preserves order | Hard to query individual elements portably | Lists are read with the parent row |
| Fewer joins for display | No foreign-key integrity | Values come from a fixed vocabulary |

If branch-level analytics becomes a requirement, `allowed_branches` should move to a `job_branches` join table.

---

## 5. Index strategy

| Index | Table | Columns | Supports |
| --- | --- | --- | --- |
| `ix_users_email` (unique) | users | email | Login, uniqueness |
| `ix_users_role_active` | users | role, is_active | Role listings, account state |
| `ix_students_enrollment_no` (unique) | students | enrollment_no | Lookup, uniqueness |
| `ix_students_department_grad` | students | department, graduation_year | Department and batch filters |
| `ix_companies_name` (unique) | companies | name | Search, uniqueness |
| `ix_jobs_company_status` | jobs | company_id, status | Recruiter dashboards, open roles |
| `ix_jobs_deadline` | jobs | deadline | Expiry checks |
| `ix_applications_status_applied` | applications | status, applied_at | Pipeline views, recent applications |
| `ix_placements_company_year` | placements | company_id, offer_date | Recruiter reports, year filters |

Composite indexes follow the leftmost-prefix rule; filters in the API match these orders.

---

## 6. Referential actions

| Parent deletion | Effect on children | Reason |
| --- | --- | --- |
| User | Student or company profile deleted | Account owns the profile |
| Student | Applications and placements deleted | Records are meaningless without the candidate |
| Company | Jobs and placements deleted | Recruiter owns its postings and offers |
| Job | Eligibility and applications deleted; placements keep `job_id = NULL` | Preserve historical offers even if a role is removed |
| Job `created_by` user | `created_by = NULL` | Authorship is informational |

All cascades are declared at the database level and mirrored by ORM relationships.

---

## 7. Migrations

### 7.1 Initial revision

| Field | Value |
| --- | --- |
| File | `backend/migrations/versions/d46582589ba0_initial_campushire_schema.py` |
| Revision | `d46582589ba0` |
| Down revision | None |
| Creates | All seven tables, constraints and indexes |

### 7.2 Commands

```bash
cd backend

# Apply all migrations
flask --app run:app db upgrade

# Inspect current revision
flask --app run:app db current

# Roll back one revision
flask --app run:app db downgrade

# Generate a new revision after model changes
flask --app run:app db migrate -m "describe change"
flask --app run:app db upgrade

# Emit MySQL DDL without a live server
flask --app run:app db upgrade --sql
```

The migration was generated against SQLite for portability and validated as MySQL DDL through the offline `--sql` mode. The test suite builds its own schema with `db.create_all()` for speed; migrations remain the production path.

### 7.3 Migration policy

- One logical change per revision with a descriptive message.
- Never edit an applied revision; add a new one.
- Review generated migrations for server defaults, index names and destructive operations.
- Back up before destructive changes.
- Test upgrade and downgrade on a copy of production data.

---

## 8. Seed dataset

`flask seed` populates an empty database; `flask seed-reset` drops, recreates and reseeds.

| Entity | Count | Notes |
| --- | --- | --- |
| Users | 23 | 1 admin, 14 students, 8 companies |
| Students | 14 | Six departments, CGPA 6.4–9.4, 0–3 backlogs |
| Companies | 8 | Product, fintech, consulting, analytics, cloud, manufacturing |
| Jobs | 13 | Mix of full-time and internships, on-campus/hybrid/remote, open/closed/draft |
| Eligibility criteria | 13 | One per job |
| Applications | 30 | Across all six statuses |
| Placements | 8 | Published offers with realistic packages |

Seed characteristics:

- Deterministic (`random.seed(42)`) so demos are repeatable.
- Relative deadlines calculated from the current date, so the dataset never goes stale.
- Valid one-page PDF resumes are generated for every student and stored under `uploads/resumes/`.
- Demo passwords: `Admin@123`, `Student@123`, `Company@123`.

---

## 9. Representative DDL

The following MySQL-compatible DDL is produced by the initial migration (abridged):

```sql
CREATE TABLE users (
  id INTEGER NOT NULL AUTO_INCREMENT,
  email VARCHAR(190) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  full_name VARCHAR(120) NOT NULL,
  phone VARCHAR(20),
  is_active BOOL NOT NULL,
  last_login_at DATETIME,
  created_at DATETIME NOT NULL,
  updated_at DATETIME NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT ck_users_role CHECK (role IN ('admin','student','company')),
  UNIQUE KEY ix_users_email (email),
  KEY ix_users_role_active (role, is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE applications (
  id INTEGER NOT NULL AUTO_INCREMENT,
  job_id INTEGER NOT NULL,
  student_id INTEGER NOT NULL,
  status VARCHAR(30) NOT NULL,
  cover_note VARCHAR(1000),
  recruiter_note VARCHAR(1000),
  applied_at DATETIME NOT NULL,
  status_updated_at DATETIME NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT ck_applications_status CHECK (
    status IN ('Applied','Under Review','Shortlisted','Interview','Selected','Rejected')
  ),
  CONSTRAINT uq_applications_job_student UNIQUE (job_id, student_id),
  CONSTRAINT fk_applications_job FOREIGN KEY (job_id)
    REFERENCES job_opportunities (id) ON DELETE CASCADE,
  CONSTRAINT fk_applications_student FOREIGN KEY (student_id)
    REFERENCES students (id) ON DELETE CASCADE,
  KEY ix_applications_status_applied (status, applied_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

---

## 10. Operational guidance

### 10.1 Backup and restore

```bash
# Logical backup
docker compose exec mysql \
  mysqldump -ucampushire -pcampushire_dev --single-transaction campushire \
  > campushire_$(date +%F).sql

# Restore
docker compose exec -T mysql \
  mysql -ucampushire -pcampushire_dev campushire < campushire_2026-11-19.sql
```

Schedule daily backups during the season and retain at least one per week.

### 10.2 Maintenance

- Monitor slow query log; review queries that scan applications or placements.
- Run `ANALYZE TABLE` after large imports.
- Archive seasons older than three years into reporting tables if volume grows.
- Keep `utf8mb4` end-to-end to support names and symbols.

### 10.3 Common checks

```sql
-- Duplicate applications (should return zero rows)
SELECT job_id, student_id, COUNT(*) FROM applications
GROUP BY job_id, student_id HAVING COUNT(*) > 1;

-- Students placed more than once for the same job (should return zero rows)
SELECT student_id, job_id, COUNT(*) FROM placement_results
WHERE job_id IS NOT NULL GROUP BY student_id, job_id HAVING COUNT(*) > 1;

-- Placement rate by department
SELECT s.department,
       COUNT(DISTINCT s.id) AS students,
       COUNT(DISTINCT p.student_id) AS placed
FROM students s LEFT JOIN placement_results p ON p.student_id = s.id
GROUP BY s.department;
```

---

## 11. Future schema evolution

| Change | Approach |
| --- | --- |
| Academic seasons | Add `seasons` and a `season_id` on jobs, applications and placements |
| Audit trail | Add `audit_events` with actor, action, entity, before/after JSON |
| Notifications | Add `notifications` with user, type, payload, read flag |
| Structured branches | Replace `allowed_branches` JSON with `job_branches` |
| Interview scheduling | Add `interviews` with application, slot, mode, outcome |
| Resume storage | Keep `resume_path` but store an object key instead of an absolute path |
| Multi-college | Add `colleges` and scope users, students, companies and jobs by college |
