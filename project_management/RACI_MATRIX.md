# RACI Matrix — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-RACI-001 |
| Version | 1.0 |
| Related | [WBS](WBS.md) · [Resources](RESOURCE_ALLOCATION.md) |
| Review | At each milestone |

---

## 1. Legend

| Letter | Meaning | Rule |
| --- | --- | --- |
| **R** | Responsible | Does the work |
| **A** | Accountable | Owns the outcome; exactly one per row |
| **C** | Consulted | Provides input before or during the work |
| **I** | Informed | Notified of progress or decisions |

Roles:

| Code | Role |
| --- | --- |
| A-L | Project Lead / Architect |
| B-E | Backend Engineer |
| C-E | Frontend Engineer |
| D-Q | QA and Documentation Engineer |
| S | Faculty sponsor |

To avoid ambiguity with the RACI letter **A**, the Lead column is written as **Lead** in the matrix, with names/codes in the header.

---

## 2. Work package assignments

| WBS | Work package | Lead | Backend | Frontend | QA/Docs | Sponsor |
| --- | --- | --- | --- | --- | --- | --- |
| 1.1 | Initiation and repository | **A** | R | R | I | I |
| 1.2 | Planning (WBS, schedule, resources) | **A** | C | C | R | I |
| 1.3 | Risk and quality planning | **A** | C | C | R | I |
| 1.4 | Monitoring and reporting | **A** | I | I | R | I |
| 1.5 | Documentation and submission | **A** | C | C | R | I |
| 2.1 | Requirements elicitation | **A** | C | C | R | C |
| 2.2 | SRS | **A** | C | C | R | C |
| 2.3 | System architecture | **A** | R | C | I | C |
| 2.4 | Database and ER design | **A** | R | I | C | I |
| 2.5 | Design system | C | I | R | C | **A** |
| 2.6 | API contract | **A** | R | C | C | I |
| 3.1 | Backend foundation | A | **R** | I | C | I |
| 3.2 | Data layer and migration | A | **R** | I | C | I |
| 3.3 | Authentication and RBAC | A | **R** | C | C | I |
| 3.4 | Student management API | A | **R** | C | C | I |
| 3.5 | Company management API | A | **R** | C | C | I |
| 3.6 | Jobs and eligibility criteria API | A | **R** | C | C | I |
| 3.7 | Eligibility engine | A | **R** | C | C | I |
| 3.8 | Applications workflow API | A | **R** | C | C | I |
| 3.9 | Placements API | A | **R** | C | C | I |
| 3.10 | Analytics and reports API | A | **R** | C | C | I |
| 3.11 | Seed data and utilities | A | **R** | I | C | I |
| 4.1 | Frontend scaffolding | A | I | **R** | I | I |
| 4.2 | UI component library | A | I | **R** | C | I |
| 4.3 | Login and registration screens | A | C | **R** | C | I |
| 4.4 | Application shell and navigation | A | I | **R** | C | I |
| 4.5 | Role dashboards and charts | A | C | **R** | C | I |
| 4.6 | Student management screens | A | C | **R** | C | I |
| 4.7 | Company management screens | A | C | **R** | C | I |
| 4.8 | Job screens and apply flow | A | C | **R** | C | I |
| 4.9 | Eligibility screens | A | C | **R** | C | I |
| 4.10 | Application screens and status workflow | A | C | **R** | C | I |
| 4.11 | Placement screens | A | C | **R** | C | I |
| 4.12 | Reports screen and CSV export | A | C | **R** | C | I |
| 4.13 | Profile and resume screens | A | C | **R** | C | I |
| 4.14 | Routing, guards and error pages | A | I | **R** | C | I |
| 5.1 | Test strategy | A | C | C | **R** | I |
| 5.2 | Backend automated tests | A | R | I | **R** | I |
| 5.3 | Integration and workflow tests | A | R | I | **R** | I |
| 5.4 | Browser UI verification | A | I | C | **R** | I |
| 5.5 | Build and migration validation | A | R | C | **R** | I |
| 5.6 | Documentation set | A | C | C | **R** | I |
| 5.7 | Jira pack and import guide | A | I | I | **R** | I |
| 5.8 | Demo rehearsal and submission | **A** | C | C | R | C |

---

## 3. Key decisions

| Decision | Lead | Backend | Frontend | QA/Docs | Sponsor |
| --- | --- | --- | --- | --- | --- |
| Technology stack | **A/R** | C | C | I | C |
| Database engine and schema | **A** | R | I | C | I |
| API envelope and error codes | **A/R** | R | C | C | I |
| Eligibility rule semantics | A | **R** | C | C | I |
| Placement auto-generation behaviour | A | **R** | C | C | I |
| Design direction and palette | C | I | **R** | C | A |
| Test exit | A | C | C | **R** | I |
| Release and submission | **A** | C | C | R | C |
| Scope change approval | **A** | C | C | C | C |

---

## 4. Milestone accountability

| Milestone | Accountable | Consulted | Informed |
| --- | --- | --- | --- |
| M1 Requirements baseline | Lead | Backend, Frontend, QA, Sponsor | Team |
| M2 Backend domain complete | Backend | Lead, QA | Sponsor |
| M3 UI complete | Frontend | Lead, QA | Sponsor |
| M4 Test exit | QA/Docs | Lead, Backend, Frontend | Sponsor |
| M5 Documentation complete | QA/Docs | Lead, Backend, Frontend | Sponsor |
| M6 Submission | Lead | All | Sponsor |

---

## 5. Operating rules

1. A row without an **A** is a planning defect; escalate to the lead.
2. A member may be **R** on many rows but **A** on few.
3. The sponsor is **C** on requirements and acceptance, not on implementation details.
4. When responsibility is unclear, the lead assigns an **A** before work starts.
5. Handover requires an update to this matrix and to the WBS.

---

## 6. Escalation path

```mermaid
flowchart LR
    Work["Work package owner<br/>(R)"] --> Lead["Project Lead<br/>(A)"]
    Lead --> Sponsor["Faculty sponsor"]
    Lead --> Team["Team decision<br/>for cross-cutting issues"]
```

| Issue | First contact | Escalation |
| --- | --- | --- |
| Technical blocker | Workstream owner | Lead |
| Schedule slip > 2 days | Lead | Sponsor |
| Security or data issue | Backend owner + Lead | Sponsor |
| Scope disagreement | Lead | Sponsor |
| Documentation gap | QA/Docs | Lead |
