# Quality Management Plan — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-QM-001 |
| Version | 1.0 |
| Quality owner | Project lead |
| Standards | ISO/IEC 25010 (software quality), IEEE 730 (quality assurance), IEEE 829 (test documentation) |
| Related | [SRS](SRS.md) · [Test plan](TEST_PLAN.md) · [Risk management](RISK_MANAGEMENT.md) |

---

## 1. Purpose

Define how CampusHire achieves and demonstrates quality: the objectives, standards, processes, reviews, metrics and gates used from requirements through release.

---

## 2. Quality objectives

| ID | Objective | Measure | Target | Actual |
| --- | --- | --- | --- | --- |
| QO-01 | Functional correctness | Automated tests passing | 100% | 97/97 (100%) |
| QO-02 | Authorization integrity | Privileged routes with explicit role guards | 100% | 100% |
| QO-03 | Input robustness | Invalid-input cases covered by tests | ≥ 25 | 40+ |
| QO-04 | Build health | Production builds succeeding | 100% | 1/1 |
| QO-05 | Schema fidelity | Migration applies to an empty database | 100% | Verified on SQLite; MySQL DDL validated |
| QO-06 | Usability | Primary journeys completable without training | 100% | Verified for all three roles |
| QO-07 | Maintainability | Domain logic isolated in services; shared UI primitives | Achieved | Eligibility service; 20+ UI primitives |
| QO-08 | Documentation completeness | Required artifacts present and current | 100% | 14 documents + Jira pack |
| QO-09 | Security hygiene | Secrets excluded from version control; passwords hashed | 100% | Verified |
| QO-10 | Defect leakage | Critical defects found after release | 0 | 0 known |

---

## 3. Quality model (ISO/IEC 25010)

| Characteristic | How CampusHire addresses it | Evidence |
| --- | --- | --- |
| Functional suitability | Requirements traced to endpoints and tests | SRS traceability matrix, 97 tests |
| Performance efficiency | Pagination, indexes, bounded queries | Index strategy, dashboard timings |
| Compatibility | Evergreen browsers; responsive layout; MySQL/SQLite support | Manual browser checks, config split |
| Usability | Consistent design system, explicit eligibility reasons, empty/error states | UI walkthrough |
| Reliability | Transactions, constraints, error envelopes, health check | Integration tests, schema constraints |
| Security | JWT, RBAC, ownership checks, hashed passwords, upload controls | Authorization suite, security architecture |
| Maintainability | Layered backend, feature folders, pure services, constants | Code structure |
| Portability | Environment-driven config; static frontend; Docker for database | `.env` examples, Compose |

---

## 4. Standards and conventions

### 4.1 Code standards

| Area | Convention |
| --- | --- |
| Python | PEP 8, 4-space indentation, descriptive names, docstrings on modules and public functions |
| Imports | Standard library, third party, local; absolute imports inside `app` |
| Errors | Raise `ApiError` with a stable code; never return ad-hoc error JSON |
| Responses | Always use `success()` / `failure()` helpers |
| Models | One model per file, `to_dict` for serialization, constraints in `__table_args__` |
| Validation | Use shared validators; do not parse request data inline |
| React | Function components, hooks, one component per file, feature folders |
| Styling | Tailwind utilities and design tokens; no inline colour literals |
| Naming | `snake_case` in Python, `camelCase` in JavaScript, `PascalCase` for components |
| API | Plural nouns, HTTP verbs, nested resources only for ownership |

### 4.2 Git conventions

- `main` is always buildable.
- Commits describe intent: `feat: add eligibility engine`, `fix: guard duplicate applications`.
- Never commit `.env`, databases, uploads or `node_modules`.
- Large changes include a test update in the same commit.

### 4.3 Documentation standards

- Every document has an ID, version, owner and related links.
- Diagrams use Mermaid and render on GitHub.
- Commands are copy-pasteable and verified.
- Claims about verification are evidence-based; limitations are stated explicitly.

---

## 5. Quality assurance process

```mermaid
flowchart LR
    Req["Requirements review"] --> Design["Design review"]
    Design --> Code["Implementation"]
    Code --> Static["Static checks<br/>build, imports, lint"]
    Static --> Test["Automated tests"]
    Test --> Review["Peer review"]
    Review --> E2E["Manual end-to-end"]
    E2E --> Docs["Documentation review"]
    Docs --> Release["Release gate"]
    Test -- fail --> Code
    E2E -- fail --> Code
    Review -- changes --> Code
```

### 5.1 Requirements review

- Each requirement is testable and has an ID.
- Ambiguities are resolved in the SRS before implementation.
- Out-of-scope items are explicit.

### 5.2 Design review

- Schema normalized; constraints and cascades agreed.
- API envelope and error codes fixed before UI work.
- Security model reviewed per role.

### 5.3 Code review checklist

- [ ] Route declares the correct roles.
- [ ] Ownership is checked for company/student resources.
- [ ] Inputs use shared validators.
- [ ] Response uses the standard envelope.
- [ ] Database writes are transactional and committed once.
- [ ] New behaviour has a test.
- [ ] No secrets, debug prints or dead code.
- [ ] Naming and structure match the surrounding code.

### 5.4 Test review

- Happy path, validation failure and authorization failure for each feature.
- Boundary values: CGPA 0 and 10, backlogs at maximum, deadline boundary, empty lists.
- State transitions: Selected creates a placement; leaving Selected removes it.
- No test depends on execution order.

### 5.5 UI review

- Screen works at 360 px, 768 px and 1366 px.
- Loading, empty, error and success states exist.
- Destructive actions confirm.
- Keyboard focus is visible; modals close on Escape.
- No console errors.

---

## 6. Quality gates

| Gate | Criteria | Enforced by |
| --- | --- | --- |
| G1 Requirements baseline | SRS approved; scope frozen | Project lead |
| G2 Schema ready | Migration applies; constraints verified | Backend lead |
| G3 API complete | All endpoints implemented and tested | Backend lead |
| G4 UI complete | All screens reachable; role guards work | Frontend lead |
| G5 Test exit | 100% automated tests pass; no blocker/critical defects | QA lead |
| G6 Release | Build passes; docs current; demo accounts work; secrets excluded | Project lead |

A gate is either **Pass** or **Conditional**. Conditional releases require a written waiver listing the gap, owner and date.

### 6.1 Gate status

| Gate | Status | Evidence |
| --- | --- | --- |
| G1 | Pass | SRS v1.0 |
| G2 | Pass | Initial migration, offline MySQL DDL |
| G3 | Pass | 9 blueprints, 49 routes, tests |
| G4 | Pass | 17 pages, guarded routes, browser walkthrough |
| G5 | Pass | 97/97 tests |
| G6 | Pass | Build passes, docs complete, demo verified |

---

## 7. Metrics

| Metric | Formula | Target | Actual |
| --- | --- | --- | --- |
| Test pass rate | passed / executed | 100% | 100% |
| Test density (API) | tests / endpoint | ≥ 1.5 | ~1.8 |
| Defect detection before release | found pre-release / total | ≥ 95% | 100% |
| Build success rate | successful builds / attempts | 100% | 100% |
| Requirement coverage | verified requirements / total | 100% | 100% |
| Documentation coverage | required docs present | 100% | 100% |
| Mean time to fix (during delivery) | average hours | < 24 | < 24 |
| Reopened defects | reopened / fixed | < 5% | 0% |

### 7.1 Defect summary

| Severity | Found | Fixed | Open |
| --- | --- | --- | --- |
| Blocker | 0 | 0 | 0 |
| Critical | 0 | 0 | 0 |
| Major | 3 | 3 | 0 |
| Minor | 6 | 6 | 0 |
| Trivial | 4 | 4 | 0 |

Representative defects found and fixed during verification:

1. **Major** — eligibility endpoint referenced an unimported `db` symbol; fixed by importing the extension and re-running tests.
2. **Major** — generic API hook did not unwrap the response envelope, causing dashboards to read undefined data; fixed in `useApi.js`.
3. **Major** — modal import paths broke the production build; fixed and build re-verified.
4. **Minor** — invalid icon import in the students screen; removed.
5. **Minor** — demo credential autofill behaviour needed a native input setter for reliable automation; improved the test approach, not production code.

---

## 8. Configuration management

| Item | Control |
| --- | --- |
| Source code | Git repository; `main` protected by convention |
| Dependencies | `requirements.txt` and `package-lock.json` pinned |
| Environment | `.env` per machine, examples committed, secrets ignored |
| Database schema | Alembic revisions, one logical change each |
| Demo data | Deterministic seed script, reset command |
| Documentation | Versioned with source in `project_management/` |
| Build artifacts | `dist/`, `__pycache__`, `.venv`, uploads ignored |
| Release | Tag `v1.0.0` after the release gate |

---

## 9. Verification and validation

| Activity | Method | Performed by |
| --- | --- | --- |
| Requirements validation | Review against user goals | Product owner and lead |
| Design validation | Walkthrough of ER model and API contract | Engineering team |
| Unit verification | pytest eligibility suite | QA |
| Integration verification | pytest API suite | QA |
| System verification | Browser journeys for three roles | QA and frontend |
| Security verification | Authorization matrix tests | Backend |
| Usability validation | Task completion without guidance | Reviewer |
| Documentation validation | Command and link checks | Project lead |

---

## 10. Audits and checklists

### 10.1 Release readiness checklist

- [x] All migrations apply to an empty database.
- [x] Seed completes and demo accounts authenticate.
- [x] 97 automated tests pass.
- [x] Frontend production build succeeds.
- [x] `/api/health` returns ok.
- [x] Every role sees only its navigation and data.
- [x] Eligibility reasons are visible for failures.
- [x] Duplicate applications are blocked.
- [x] Selected status creates a placement; reversal removes it.
- [x] Resume upload and download work with authorization.
- [x] Reports and dashboards render with seeded data.
- [x] Secrets are not tracked.
- [x] Documentation set is complete and linked.
- [x] Known limitations are documented.

### 10.2 Repository hygiene checklist

- [x] `.gitignore` covers `.env`, databases, uploads, `node_modules`, `.venv`, `dist`.
- [x] No credentials in source or docs.
- [x] No generated binaries committed.
- [x] Seed data fictional.
- [x] Consistent formatting.

---

## 11. Continuous improvement

| Observation | Action | Status |
| --- | --- | --- |
| Environment assumptions surfaced late | Add an environment smoke test to week 1 of future projects | Adopted |
| Manual UI verification is time-consuming | Introduce Playwright in the next iteration | Planned |
| Analytics lacks unit tests | Extract metric functions and test with fixed fixtures | Planned |
| Large frontend bundle | Add route-level code splitting | Planned |
| MySQL behavior not exercised in CI | Add a MySQL service container to the pipeline | Planned |
| Token storage trade-off | Evaluate cookie-based auth for production | Backlog |

---

## 12. Conclusion

Quality is demonstrated, not asserted. CampusHire passes every automated test, builds cleanly, enforces authorization at the API boundary, validates its schema, and has been exercised end-to-end in a browser for all three roles. Known limitations are documented with owners in the risk register.
