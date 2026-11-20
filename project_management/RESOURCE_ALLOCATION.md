# Resource Allocation — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-RES-001 |
| Version | 1.0 |
| Team size | 4 (with role overlap) |
| Planned effort | 175 person-days over 13 weeks |
| Available capacity | 214.5 person-days |
| Utilization | 81.6% |
| Related | [WBS](WBS.md) · [RACI](RACI_MATRIX.md) · [Schedule](PROJECT_SCHEDULE.md) |

---

## 1. Team structure

```mermaid
flowchart TB
    Sponsor["Faculty sponsor<br/>review and acceptance"]
    PL["A · Project Lead<br/>Architect · 50%"]

    BE["B · Backend Engineer<br/>100%"]
    FE["C · Frontend Engineer<br/>100%"]
    QA["D · QA and Documentation<br/>80%"]

    Sponsor --> PL
    PL --> BE
    PL --> FE
    PL --> QA
    BE <--> FE
    QA <--> BE
    QA <--> FE
```

Team members may hold overlapping skills; the diagram shows primary ownership, not exclusivity.

---

## 2. Roles and responsibilities

| Code | Role | Primary responsibilities | Skills |
| --- | --- | --- | --- |
| A | Project Lead / Architect | Scope, architecture, API contract, integration decisions, risk and schedule, final review | System design, Flask, React, SQL, communication |
| B | Backend Engineer | Models, migrations, auth, RBAC, domain APIs, seed data, backend tests | Python, SQLAlchemy, MySQL, pytest, security |
| C | Frontend Engineer | Design system, all screens, charts, routing, API integration, responsive behaviour | React, Tailwind, Vite, Axios, Recharts, UX |
| D | QA and Documentation Engineer | Test plan and execution, browser verification, documentation set, Jira pack, release checklist | Testing, technical writing, Mermaid, Jira |
| S | Faculty sponsor | Requirements validation, milestone acceptance, feedback | Domain and academic oversight |

---

## 3. Allocation by phase

Percentages are share of a full-time week.

| Phase | Weeks | A · Lead | B · Backend | C · Frontend | D · QA/Docs |
| --- | --- | --- | --- | --- | --- |
| Discovery and design | 1–2 | 80% | 50% | 30% | 50% |
| Backend core | 3–4 | 40% | 100% | 20% | 40% |
| Backend domain | 5–7 | 40% | 100% | 40% | 40% |
| Frontend build | 8–10 | 30% | 20% | 100% | 50% |
| Verification | 11 | 50% | 60% | 60% | 100% |
| Documentation | 12 | 60% | 20% | 20% | 100% |
| Buffer and demo | 13 | 60% | 20% | 20% | 80% |

```mermaid
gantt
    title Allocation profile
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    section Lead
    Discovery and design :2026-08-24, 10d
    Backend oversight    :2026-09-07, 45d
    Frontend oversight   :2026-10-12, 20d
    Verification and docs:2026-11-05, 16d
    section Backend
    Core and domain      :2026-09-07, 45d
    Support              :2026-10-19, 33d
    section Frontend
    Discovery support    :2026-08-24, 10d
    Backend support      :2026-09-07, 25d
    Screens              :2026-10-12, 20d
    Polish and fixes     :2026-11-02, 19d
    section QA and Docs
    Planning             :2026-08-24, 15d
    Continuous QA        :2026-09-08, 50d
    Verification         :2026-11-05, 12d
    Documentation        :2026-11-10, 11d
```

---

## 4. Capacity and utilization

Working days per person over 13 weeks: **65**.

| Member | Allocation | Capacity (pd) | Planned (pd) | Utilization |
| --- | --- | --- | --- | --- |
| A · Lead | 50% | 32.5 | 30 | 92% |
| B · Backend | 100% | 65 | 45 | 69% |
| C · Frontend | 100% | 65 | 48 | 74% |
| D · QA/Docs | 80% | 52 | 52 | 100% |
| **Total** | | **214.5** | **175** | **81.6%** |

The remaining capacity is deliberate: it absorbs reviews, environment troubleshooting and unplanned rework. QA/docs is fully loaded, so any extra documentation work is shared with the lead.

---

## 5. Tooling and software

| Tool | Purpose | Cost |
| --- | --- | --- |
| Git + GitHub | Version control, review | Free |
| VS Code | IDE | Free |
| Python 3.11+ | Runtime | Free |
| Node.js 18+ | Frontend toolchain | Free |
| Docker Desktop | MySQL and Adminer | Free for education |
| MySQL 8.4 | Production database | Free |
| Adminer | Database inspection | Free |
| pytest | Automated tests | Free |
| Vite + React + Tailwind | Frontend | Free |
| Recharts + Lucide | Charts and icons | Free |
| Jira Cloud Free | Task tracking | Free (up to 10 users) |
| draw.io / Mermaid | Diagrams | Free |
| Postman or cURL | API exploration | Free |

No paid licences are required.

---

## 6. Infrastructure

| Resource | Specification | Purpose |
| --- | --- | --- |
| Development laptop | 8 GB RAM, 4 cores, 20 GB free | Build, run both tiers and MySQL |
| Database container | MySQL 8.4, 1 GB memory | Local persistence |
| Adminer container | Lightweight PHP app | Query inspection |
| Repository | GitHub private/public repo | Source and docs |
| Browser | Chrome/Edge/Firefox current | UI verification |
| Backup | Local archive plus Git | Repository and database dumps |

### 6.1 Environment matrix

| Environment | Frontend | Backend | Database |
| --- | --- | --- | --- |
| Development | Vite 5173 with proxy | Flask 5001, debug optional | MySQL 8.4 or SQLite |
| Test | — | pytest test client | In-memory SQLite |
| Demo | Vite 5173 | Flask 5001 | Seeded SQLite or MySQL |
| Production reference | Static `dist` behind proxy | Gunicorn workers | Managed MySQL 8 |

---

## 7. Budget

| Item | Basis | Cost (INR) |
| --- | --- | --- |
| Software and tools | Open source | 0 |
| Hosting | Local evaluation; optional free-tier deployment | 0 |
| Domain (optional) | One year | 900–1,200 |
| Printing and binding (optional) | Report copies | 500–1,000 |
| **Total** | | **0–2,200** |

Notional labour: 175 person-days at an academic rate of ₹1,000/day = **₹1,75,000**. This is an accounting figure, not an actual expenditure.

---

## 8. Resource risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| One member unavailable | Schedule slip on owned packages | Documented handovers; overlapping skills; WBS and docs up to date |
| QA/docs fully loaded | Documentation delay | Lead shares writing; templates prepared early |
| Laptop cannot run MySQL container | No live database | SQLite demo path; offline DDL validation |
| Browser tooling instability | Manual verification delays | Fall back to API tests and direct HTTP checks; document results |
| Tool version drift | Build differences | Pinned `requirements.txt` and `package-lock.json` |

---

## 9. Onboarding

A new contributor can start in under an hour:

1. Clone the repository.
2. Read `README.md` and `project_management/SYSTEM_ARCHITECTURE.md`.
3. Start MySQL with Docker Compose.
4. Create the backend virtualenv, copy `.env.example`, run migrations and seed.
5. Start the frontend with `npm install && npm run dev`.
6. Sign in with the demo accounts.
7. Run `pytest` and confirm 97 passing tests.

No undocumented local configuration is required.

---

## 10. Governance

- The lead approves scope, architecture and release.
- The backend and frontend owners approve changes in their areas.
- QA owns the test exit gate.
- The sponsor accepts milestones.
- Responsibility details are in [RACI_MATRIX.md](RACI_MATRIX.md).
