# System Architecture — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-ARCH-001 |
| Version | 1.0 |
| Audience | Developers, reviewers, evaluators |
| Related | [SRS](SRS.md) · [Database design](DATABASE_DESIGN.md) · [API documentation](API_DOCUMENTATION.md) |

---

## 1. Architectural goals

| Goal | Architectural response |
| --- | --- |
| Clear separation of concerns | Three-tier application: React SPA, stateless Flask API, MySQL |
| Enforceable security | JWT authentication, server-side RBAC, per-resource ownership checks |
| Deterministic business rules | Pure eligibility service shared by API, seed and tests |
| Data integrity | Normalized schema, foreign keys, check and unique constraints |
| Testability | App factory, injectable config, in-memory database for tests, pure services |
| Evolvability | Blueprint modules, Alembic migrations, component-based UI |
| Demonstration quality | Realistic seed dataset, professional UI, complete documentation |

---

## 2. System context

```mermaid
flowchart LR
    Officer([Placement Officer])
    Student([Student])
    Recruiter([Recruiter])

    SPA["CampusHire Web App<br/>React + Vite"]
    API["CampusHire REST API<br/>Flask + SQLAlchemy"]
    DB[("MySQL 8.4<br/>campushire")]
    FS[("Resume storage<br/>filesystem")]
    Adminer["Adminer<br/>(development)"]

    Officer -->|HTTPS| SPA
    Student -->|HTTPS| SPA
    Recruiter -->|HTTPS| SPA
    SPA -->|"JSON / JWT<br/>/api/*"| API
    API -->|"SQL / PyMySQL"| DB
    API -->|"read / write"| FS
    Adminer -.->|SQL| DB
```

The browser never talks to MySQL. The API is the only component with database credentials. Adminer is a development convenience and is not exposed in production.

---

## 3. Container view

```mermaid
flowchart TB
    subgraph Browser
        Router["React Router<br/>role guards"]
        Pages["Pages<br/>17 screens"]
        UI["Shared UI<br/>buttons, tables, modals, charts"]
        State["Contexts<br/>Auth, Toast"]
        Client["Axios client<br/>token + error normalization"]
        Router --> Pages
        Pages --> UI
        Pages --> State
        Pages --> Client
    end

    subgraph Server["Flask application"]
        CORS["CORS"]
        JWT["JWT manager<br/>callbacks"]
        BP["Blueprints<br/>auth, students, companies, jobs,<br/>eligibility, applications, placements,<br/>analytics, meta"]
        Guards["RBAC guards<br/>role + ownership"]
        Services["Domain services<br/>eligibility"]
        Models["SQLAlchemy models"]
        Validators["Validators<br/>email, phone, numbers, enums, dates"]
        Errors["Error handlers<br/>uniform envelope"]
        CORS --> JWT --> BP
        BP --> Guards
        BP --> Services
        BP --> Validators
        BP --> Models
        BP --> Errors
    end

    subgraph Data
        MySQL[("MySQL 8.4")]
        Uploads[("uploads/resumes")]
    end

    Client -->|"HTTP + Bearer token"| CORS
    Models -->|"SQLAlchemy / PyMySQL"| MySQL
    BP -->|"save_resume / send_file"| Uploads
```

### 3.1 Frontend responsibilities

| Module | Responsibility |
| --- | --- |
| `src/App.jsx` | Route table, public-only and role guards |
| `pages/` | Screen composition and role-specific views |
| `components/ui` | Design-system primitives: buttons, inputs, cards, badges, tables, modals, feedback, tabs, stats |
| `components/layout` | Sidebar, top bar, dashboard shell |
| `components/{students,companies,jobs,applications,placements}` | Feature modals and detail views |
| `components/charts` | Recharts theme shared by dashboards |
| `context/AuthContext` | Token persistence, login, register, logout, profile refresh |
| `context/ToastContext` | Success/error notifications |
| `lib/api.js` | Axios instance, base URL, token header, error normalization |
| `lib/useApi.js` | Declarative fetching with loading/error state |
| `lib/format.js` | Currency, dates, labels, initials |

The SPA is a static bundle after `npm run build`. It has no server-side rendering and no secrets.

### 3.2 Backend responsibilities

| Layer | Files | Responsibility |
| --- | --- | --- |
| Application factory | `app/__init__.py` | Config loading, extension wiring, blueprint registration, error handlers, JWT callbacks, CLI commands |
| HTTP interface | `app/api/*.py` | Routing, request parsing, response envelopes, authorization |
| Domain services | `app/services/eligibility.py` | Pure, database-independent eligibility evaluation |
| Persistence | `app/models/*.py` | Schema, relationships, serialization |
| Utilities | `app/utils/` | Auth guards, validators, uploads, time, responses |
| Reference data | `app/constants.py` | Roles, statuses, departments, years, job types, modes |
| Seed | `app/seed.py` | Realistic demo dataset and resume generation |
| Migrations | `migrations/` | Alembic environment and initial revision |

---

## 4. Request lifecycle

### 4.1 Authenticated API call

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser (React)
    participant V as Vite / Reverse proxy
    participant F as Flask app
    participant J as JWT manager
    participant G as RBAC guard
    participant M as SQLAlchemy models
    participant D as MySQL

    B->>V: GET /api/jobs (Authorization: Bearer ...)
    V->>F: proxy request
    F->>J: verify signature and expiry
    J-->>F: identity + role claims, user lookup
    F->>G: check role and resource ownership
    G-->>F: allowed
    F->>M: query with filters and pagination
    M->>D: parameterized SQL
    D-->>M: rows
    M-->>F: model instances
    F-->>B: 200 {success, data, meta}
```

### 4.2 Login

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant SPA as React app
    participant API as Flask auth blueprint
    participant DB as MySQL

    U->>SPA: email + password
    SPA->>API: POST /api/auth/login
    API->>DB: lookup user by lower(email)
    DB-->>API: user or none
    API->>API: verify password hash
    alt valid and active
        API->>DB: update last_login_at
        API-->>SPA: 200 access_token + user
        SPA->>SPA: store token and user, route by role
    else invalid or inactive
        API-->>SPA: 401 invalid_credentials / 403 account_inactive
        SPA-->>U: inline error message
    end
```

### 4.3 Apply to a job

```mermaid
sequenceDiagram
    autonumber
    participant S as Student UI
    participant A as Applications API
    participant E as Eligibility engine
    participant DB as MySQL

    S->>A: POST /api/applications {job_id, cover_note}
    A->>DB: load job, existing application
    alt closed, expired or duplicate
        A-->>S: 409 with specific error code
    else open and unique
        A->>E: evaluate(student, job)
        E-->>A: eligible, reasons, checks
        alt ineligible
            A-->>S: 403 not_eligible + reasons
        else eligible
            A->>DB: insert application (Applied)
            DB-->>A: application id
            A-->>S: 201 application
        end
    end
```

### 4.4 Status update with automatic placement

```mermaid
sequenceDiagram
    autonumber
    participant R as Recruiter / Admin UI
    participant A as Applications API
    participant DB as MySQL

    R->>A: PATCH /api/applications/:id/status {status}
    A->>DB: load application + job ownership
    alt company does not own job
        A-->>R: 403 forbidden
    else allowed
        A->>DB: update status and note
        alt new status = Selected
            A->>DB: find placement (student, job)
            alt no placement
                A->>DB: insert published placement
            end
        else leaving Selected
            A->>DB: delete stale placement
        end
        A-->>R: 200 application (+ placement)
    end
```

The application update and placement write occur in one transaction. If either fails, the request rolls back.

---

## 5. Data architecture

```mermaid
erDiagram
    USERS ||--o| STUDENTS : "has profile"
    USERS ||--o| COMPANIES : "has profile"
    COMPANIES ||--o{ JOB_OPPORTUNITIES : posts
    JOB_OPPORTUNITIES ||--o| ELIGIBILITY_CRITERIA : defines
    STUDENTS ||--o{ APPLICATIONS : submits
    JOB_OPPORTUNITIES ||--o{ APPLICATIONS : receives
    STUDENTS ||--o{ PLACEMENT_RESULTS : earns
    COMPANIES ||--o{ PLACEMENT_RESULTS : offers
    JOB_OPPORTUNITIES ||--o{ PLACEMENT_RESULTS : sources
```

Full column-level detail, constraints and normalization rationale are in [DATABASE_DESIGN.md](DATABASE_DESIGN.md).

---

## 6. Deployment topology

### 6.1 Development

```mermaid
flowchart LR
    Dev["Developer browser"]
    Vite["Vite dev server :5173<br/>HMR + /api proxy"]
    Flask["Flask :5001<br/>debug optional"]
    MySQL[("MySQL :3306")]
    Adminer["Adminer :8080"]

    Dev --> Vite
    Vite -->|"/api"| Flask
    Flask --> MySQL
    Adminer --> MySQL
```

### 6.2 Production reference

```mermaid
flowchart LR
    Client["Browser"]
    Proxy["Reverse proxy / TLS<br/>serves dist + proxies /api"]
    App1["Gunicorn worker"]
    App2["Gunicorn worker"]
    DB[("Managed MySQL 8")]
    Store[("Object storage<br/>resumes")]

    Client -->|HTTPS| Proxy
    Proxy --> App1
    Proxy --> App2
    App1 --> DB
    App2 --> DB
    App1 --> Store
    App2 --> Store
```

Production notes:

- Serve `frontend/dist` as static assets and proxy `/api` to Gunicorn.
- Run `flask db upgrade` as a release step, not on every process start.
- Use a managed MySQL instance with automated backups.
- Terminate TLS at the proxy; enable HSTS.
- Replace local resume storage with object storage for multi-instance deployments.
- Add rate limiting and request-size limits at the proxy.

---

## 7. Security architecture

```mermaid
flowchart TB
    Request["Incoming request"]
    Token{"Bearer token<br/>valid?"}
    Role{"Role allowed<br/>for route?"}
    Owner{"Owns resource?"}
    Handler["Handler"]
    DB[("Database")]

    Request --> Token
    Token -- no --> E401["401 token_expired /<br/>invalid_token /<br/>authorization_required"]
    Token -- yes --> Role
    Role -- no --> E403["403 forbidden"]
    Role -- yes --> Owner
    Owner -- no --> E403
    Owner -- yes --> Handler
    Handler --> DB
```

Controls implemented:

| Control | Implementation |
| --- | --- |
| Password storage | Werkzeug PBKDF2 hash with per-password salt |
| Token format | Signed JWT with `sub`, `role`, `iat`, `exp`, `jti` |
| Role enforcement | `@role_required(...)` on privileged routes |
| Resource ownership | Explicit checks for company jobs, student records, applications, resumes |
| Account state | User lookup per request; inactive users rejected |
| Input validation | Shared validators for email, phone, password strength, enums, numbers, dates |
| Upload safety | Extension allow-list, 5 MB cap, generated filenames, no executable types |
| SQL injection | ORM and parameter binding |
| CORS | Configured origin allow-list on `/api/*` |
| Error hygiene | Generic 500 message; details logged server-side |
| Secret management | `.env` excluded from git; examples contain placeholders |

Residual risks and mitigations are tracked in [RISK_MANAGEMENT.md](RISK_MANAGEMENT.md).

---

## 8. Design decisions

| ID | Decision | Rationale | Trade-off |
| --- | --- | --- | --- |
| ADR-01 | Flask + SQLAlchemy rather than Django | Small, explicit API surface; strong fit for a REST SPA; lightweight test setup | Fewer batteries included (admin, auth UI) |
| ADR-02 | JWT bearer tokens | Stateless horizontal scaling; simple SPA integration | No server-side revocation; short expiry mitigates |
| ADR-03 | Pure eligibility service | Deterministic, testable without DB; reusable by seed and analytics | Callers must pass complete objects |
| ADR-04 | Auto-create placement on Selected | Keeps pipeline and results consistent with one action | Admins must understand derived records |
| ADR-05 | JSON columns for skills, branches, responsibilities | Avoids join tables for small ordered lists; MySQL 8 JSON support | Cannot index individual values portably |
| ADR-06 | Numeric(4,2) / Numeric(6,2) for CGPA and package | Exact decimal semantics for academic and salary data | Serialized to float at the API boundary |
| ADR-07 | Vite proxy in development | No CORS friction locally; production uses same-origin proxy | Two processes during development |
| ADR-08 | SQLite for tests | Fast, isolated, no external service | Some MySQL-specific behavior validated separately |
| ADR-09 | Shared UI primitives | Consistent enterprise look and accessible behavior | Initial component investment |
| ADR-10 | CSV-based Jira import | Works without paid integrations or API tokens | Manual import step |

---

## 9. Cross-cutting concerns

### 9.1 Error handling

- Domain errors raise `ApiError(message, status, code, details)`.
- A single handler converts them to `{success:false, error:{code,message,details}}`.
- Database errors are logged and returned as a generic 500 after rollback.
- HTTP errors (404, 405, 413) are normalized into the same envelope.
- In testing mode unexpected exceptions are re-raised so tests fail loudly.

### 9.2 Validation

Validators normalize and bound all external input: strings with length limits, emails via `email-validator`, phone patterns, password strength (minimum 8 characters with a letter and a number), pagination bounds, enums, integers, decimals, dates and datetimes.

### 9.3 Observability

- Structured request logging through Flask's logger with method and path on errors.
- Health endpoint for liveness probes.
- Error responses carry stable machine-readable codes for client handling.
- Future: request IDs, latency histograms and audit tables.

### 9.4 Performance

- Indexes on role/active, student department/year, job company/status, deadlines, application status/time, placement company/date.
- Pagination on all collections.
- Aggregations computed in SQL where possible; the eight-month trend is computed portably in Python over a small result set.
- Frontend builds a single bundle; route-level code splitting is the next optimization.

### 9.5 Extensibility

- Add a feature by creating a blueprint, model and page, then registering the blueprint and route.
- Swap the eligibility engine for a rules table without changing callers.
- Add refresh tokens or cookie auth inside the auth module.
- Add notifications by subscribing to status changes in the applications service.

---

## 10. Architectural constraints and known gaps

1. No background job queue; analytics and seeding run inline.
2. No audit trail for administrative edits.
3. No refresh-token rotation; users re-authenticate after expiry.
4. No per-tenant isolation; one deployment serves one college.
5. Local file storage requires a shared volume for multiple API instances.
6. CSV export is generated client-side from API data.
