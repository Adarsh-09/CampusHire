# Jira Setup and Import Guide — CampusHire

| Field | Value |
| --- | --- |
| Document ID | CH-JIRA-001 |
| Version | 1.0 |
| Artifact pack | `project_management/jira/` |
| Target | Jira Cloud Free (or Jira Server/Data Center) |
| Issues | 9 epics, 56 stories/tasks, 10 subtasks |

---

## 1. What is included

| File | Contents | Rows |
| --- | --- | --- |
| `jira/epics.csv` | Nine epics aligned to the WBS | 9 |
| `jira/stories.csv` | Stories and tasks with points, sprint, labels and epic links | 56 |
| `jira/subtasks.csv` | Engineering subtasks linked to parent stories | 10 |
| `jira/README.md` | Short import order and field notes | — |

The pack is a planning baseline. All issues import with status **Done** because the v1.0 scope is implemented; reset statuses to **To Do** if you want to simulate delivery from scratch.

---

## 2. Project setup

### 2.1 Create the project

1. Sign in to Jira Cloud.
2. **Projects → Create project**.
3. Choose **Software development → Scrum**.
4. Name: `CampusHire`.
5. Key: `CH`.
6. Select **Team-managed** for the simplest field model, or **Company-managed** if your course requires a shared workflow. The CSV supports both through `Epic Link` and `Parent` (see section 5).
7. Create the project.

### 2.2 Issue types

Default Software project issue types are sufficient:

| Issue type | Usage |
| --- | --- |
| Epic | Nine delivery epics |
| Story | User-facing increments |
| Task | Engineering or documentation work |
| Sub-task | Granular engineering steps |

If your project lacks **Sub-task**, enable it under **Project settings → Issue types**.

### 2.3 Workflow

Use the default workflow or configure:

```mermaid
flowchart LR
    Todo["To Do"] --> Progress["In Progress"]
    Progress --> Review["In Review"]
    Review --> Done["Done"]
    Review --> Progress
    Done --> Reopened["Reopened"]
    Reopened --> Progress
```

| Status | Category | Meaning |
| --- | --- | --- |
| To Do | To Do | Groomed and ready |
| In Progress | In Progress | Actively being worked |
| In Review | In Progress | Code or document review |
| Done | Done | Acceptance criteria met |
| Reopened | To Do | Failed verification |

Transitions:

| From | To | Condition |
| --- | --- | --- |
| To Do | In Progress | Assignee starts work |
| In Progress | In Review | Pull request or document ready |
| In Review | Done | Reviewer approves; tests pass |
| In Review | In Progress | Review comments |
| Done | Reopened | Defect found |

### 2.4 Custom fields

Create or map these fields:

| Field | Type | Values |
| --- | --- | --- |
| Story Points | Number | 1, 2, 3, 5, 8, 13 |
| Sprint | Sprint | `CH Sprint 1` … `CH Sprint 6` |
| Epic Link | Epic link (company-managed) | Epic issue key |
| Parent | Parent link (team-managed / sub-tasks) | Story key |
| Components | Component | API, Database, UI, Testing, Documentation, DevOps |
| Labels | Labels | backend, frontend, database, security, testing, docs, devops, analytics |

### 2.5 Components and versions

Create components:

`API`, `Database`, `UI`, `Testing`, `Documentation`, `DevOps`.

Create a fix version `v1.0.0` and assign it after import.

---

## 3. Import order

Import the files **in this order** so parent references resolve:

```mermaid
flowchart LR
    E["1. epics.csv"] --> S["2. stories.csv"]
    S --> T["3. subtasks.csv"]
    T --> V["Verify hierarchy"]
    V --> A["Assign owners and sprints"]
```

For each file:

1. **Settings → System → External system import → CSV** (or **Issues → Import issues**).
2. Choose the file.
3. Select the `CampusHire` project.
4. Set the file encoding to **UTF-8**.
5. Set the delimiter to **comma**.
6. Map columns (section 5).
7. Choose how to handle duplicate keys: **Create new issues** for a fresh project.
8. Run the import and review the summary.
9. Only after epics import successfully, import stories, then subtasks.

> If your Jira edition hides CSV import under a different menu, use **Issues → Import issues → CSV** or the **External System Import** administration page.

---

## 4. CSV field reference

### 4.1 epics.csv

| Column | Maps to | Notes |
| --- | --- | --- |
| `Summary` | Summary | Epic title |
| `Issue Type` | Issue Type | `Epic` |
| `Issue Key` | Issue key / external ID | `CH-E1`…`CH-E9` |
| `Epic Name` | Epic Name (company-managed) | Same as summary; required for classic epic field |
| `Description` | Description | Single line |
| `Priority` | Priority | `High`, `Medium`, `Low` |
| `Labels` | Labels | Comma-separated inside a quoted field |
| `Status` | Status | `Done` |
| `Components` | Components | Primary component |

### 4.2 stories.csv

| Column | Maps to | Notes |
| --- | --- | --- |
| `Summary` | Summary | Issue title |
| `Issue Type` | Issue Type | `Story` or `Task` |
| `Issue Key` | Issue key / external ID | `CH-101`…`CH-156` |
| `Epic Link` | Epic Link | Epic key, e.g. `CH-E1` |
| `Parent` | Parent | Leave empty for stories; used by team-managed epics if you remap |
| `Description` | Description | Acceptance-oriented single line |
| `Priority` | Priority | `Highest`, `High`, `Medium`, `Low` |
| `Labels` | Labels | Comma-separated inside quotes |
| `Story Points` | Story Points | Fibonacci |
| `Sprint` | Sprint | `CH Sprint 1`…`6` |
| `Status` | Status | `Done` |
| `Components` | Components | API, UI, etc. |
| `Assignee` | Assignee | Empty; assign after import |

### 4.3 subtasks.csv

| Column | Maps to | Notes |
| --- | --- | --- |
| `Summary` | Summary | Subtask title |
| `Issue Type` | Issue Type | `Sub-task` |
| `Issue Key` | Issue key / external ID | `CH-201`…`CH-210` |
| `Parent` | Parent | Must match a story key imported in step 2 |
| `Description` | Description | Single line |
| `Priority` | Priority | `High` or `Medium` |
| `Labels` | Labels | `backend`, `frontend`, `testing` |
| `Story Points` | Story Points | Optional for subtasks |
| `Sprint` | Sprint | Inherit from parent if required |
| `Status` | Status | `Done` |

### 4.4 Mapping tips

- If the importer does not recognise `Issue Key`, map it to **External issue ID**. Jira uses it to preserve parent links.
- If `Epic Link` is unavailable (team-managed project), map the `Epic Link` column to **Parent** instead.
- If `Sprint` is unavailable, create the sprints first under **Backlog → Create sprint**, then re-import or bulk-edit.
- If `Story Points` is not offered, add the field to the issue screen first.
- Never map two source columns to the same Jira field.

---

## 5. Post-import configuration

### 5.1 Assign owners

| Area | Suggested assignee role |
| --- | --- |
| Epics E1, E2, E5, E6 | Backend Engineer |
| Epics E3, E4 | Backend + Frontend |
| Epics E7, E8 | Frontend Engineer |
| Epic E9 | QA and Documentation Engineer |
| Documentation tasks | QA/Docs |
| Release checklist | Project Lead |

### 5.2 Sprints

| Sprint | Focus | Weeks |
| --- | --- | --- |
| CH Sprint 1 | Discovery, tooling, design system, schema | 1–2 |
| CH Sprint 2 | Auth, RBAC, shell, UI kit | 3–4 |
| CH Sprint 3 | Students, companies, jobs, eligibility | 5–6 |
| CH Sprint 4 | Applications, placements, workflow | 7–8 |
| CH Sprint 5 | Dashboards, reports, role screens | 9–10 |
| CH Sprint 6 | Verification, documentation, release | 11–13 |

Create the sprints, then bulk-edit issues by the `Sprint` value if the importer could not set it.

### 5.3 Board configuration

- **Columns:** To Do · In Progress · In Review · Done.
- **Swimlanes:** Epic.
- **Quick filters:**
  - `Backend` → `component = API`
  - `Frontend` → `component = UI`
  - `My work` → `assignee = currentUser()`
  - `Bugs` → `issuetype = Bug`
- **Card layout:** show story points, priority, labels.
- **Estimation:** story points.

### 5.4 Automation suggestions

| Trigger | Action |
| --- | --- |
| Issue transitioned to In Review | Assign to reviewer; add comment with PR checklist |
| Issue transitioned to Done | Clear due date; notify QA |
| Bug created with priority Highest | Add label `hotfix`; notify lead |
| Sprint started | Post scope summary to the team channel |
| Issue stale for 5 days In Progress | Add comment asking for status |

---

## 6. JQL examples

```jql
# All open work in the current sprint
project = CH AND sprint in openSprints() AND status != Done ORDER BY rank ASC

# Backend API work
project = CH AND component = API AND status != Done

# High-priority frontend work
project = CH AND component = UI AND priority in (Highest, High)

# Epics and their progress
project = CH AND issuetype = Epic ORDER BY key ASC

# Unassigned issues
project = CH AND assignee is EMPTY AND status != Done

# Work completed in the last sprint
project = CH AND sprint in closedSprints() AND status = Done

# Documentation tasks
project = CH AND labels = docs

# Everything linked to the eligibility epic
project = CH AND "Epic Link" = CH-E5
```

Team-managed projects may use `parent = CH-E5` instead of `"Epic Link"`.

---

## 7. Definition of Ready

An issue is ready when:

- [ ] Summary states the user or system outcome.
- [ ] Description includes context and acceptance criteria.
- [ ] Story points are estimated.
- [ ] Dependencies are linked.
- [ ] Component and labels are set.
- [ ] Design or API contract exists where needed.
- [ ] The issue fits within one sprint.

## 8. Definition of Done

- [ ] Acceptance criteria met.
- [ ] Code reviewed or document reviewed.
- [ ] Automated tests pass (or manual evidence recorded).
- [ ] No new console or server errors.
- [ ] Authorization checked for new endpoints or screens.
- [ ] Documentation updated when behaviour changes.
- [ ] Demo data still works.
- [ ] Issue transitioned to Done with evidence linked.

---

## 9. Epic overview

| Key | Epic | Stories/tasks | Points |
| --- | --- | --- | --- |
| CH-E1 | Foundations and DevOps | 6 | 16 |
| CH-E2 | Authentication and access control | 6 | 23 |
| CH-E3 | Student management | 6 | 26 |
| CH-E4 | Company and opportunity management | 7 | 33 |
| CH-E5 | Eligibility engine | 4 | 18 |
| CH-E6 | Applications and placement workflow | 8 | 39 |
| CH-E7 | Analytics, reports and dashboards | 6 | 33 |
| CH-E8 | Frontend experience and design system | 5 | 22 |
| CH-E9 | Quality assurance and documentation | 8 | 41 |

Story points measure relative complexity, not person-days; the WBS remains the effort baseline.

---

## 10. Sprint plan

| Sprint | Goal | Key issues |
| --- | --- | --- |
| 1 | Foundation and design | CH-101…105, CH-144, CH-152 |
| 2 | Secure identity and shell | CH-106…112, CH-145, CH-146 |
| 3 | Profiles, opportunities and eligibility | CH-113…129 |
| 4 | Applications and offers | CH-130…137 |
| 5 | Dashboards, reports and role screens | CH-116…118, CH-123…125, CH-135…136, CH-138…143 |
| 6 | Verification, docs and release | CH-147…156 |

Some issues span sprints; the sprint column in the CSV is the initial placement.

---

## 11. Troubleshooting

| Import message | Cause | Fix |
| --- | --- | --- |
| `Issue type 'Epic' is not valid` | Project lacks epics or uses a custom type | Enable epics or map to the project's epic type |
| `Epic Link field is not available` | Team-managed project | Map the column to `Parent` |
| `Parent not found` | Stories imported after subtasks, or wrong key | Import in order: epics → stories → subtasks |
| `Sprint does not exist` | Sprint not created | Create sprints before import or bulk-edit after |
| `Story Points field not found` | Field absent from screens | Add the field, then re-import |
| `User not found` | Assignee email not in the site | Leave assignee empty and assign post-import |
| `Status 'Done' not valid` | Custom workflow lacks the status | Add the status or change the CSV to `To Do` |
| CSV appears in one column | Wrong delimiter or locale | Use comma delimiter with UTF-8; avoid semicolons |
| Garbled characters | Encoding | Save as UTF-8 without BOM |

---

## 12. Manual alternative

If CSV import is unavailable:

1. Create the nine epics from `epics.csv`.
2. Create stories in WBS order.
3. Link stories to epics.
4. Add subtasks under CH-103, CH-121, CH-126, CH-130, CH-132, CH-145 and CH-149.
5. Apply the sprint plan and points from the CSV.

This takes longer but produces an identical structure.

---

## 13. Reporting

Recommended dashboards:

| Dashboard | Gadgets |
| --- | --- |
| Delivery overview | Sprint burndown, epic progress, cumulative flow |
| Quality | Open bugs by severity, test tasks, defects found vs fixed |
| Team workload | Assignee load, unassigned issues, sprint scope |
| Release readiness | Done vs total by epic, blockers, documentation tasks |

Export a sprint report at each milestone as evidence for the project review.
