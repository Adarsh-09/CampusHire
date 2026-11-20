# CampusHire Jira CSV pack

Ready-to-import backlog for the CampusHire project.

| File | Issues | Import order |
| --- | --- | --- |
| `epics.csv` | 9 epics | 1 |
| `stories.csv` | 56 stories and tasks | 2 |
| `subtasks.csv` | 10 subtasks | 3 |

All files are UTF-8, comma-delimited, with a header row and every text field quoted.

## Before importing

1. Create a Scrum project with key `CH`.
2. Ensure Epics, Stories, Tasks and Sub-tasks are enabled.
3. Create sprints `CH Sprint 1` to `CH Sprint 6` if your importer requires existing sprints.
4. Add the Story Points field to the issue screens.

## Import

Use **Issues → Import issues → CSV** (or **External System Import → CSV**) and import in the order above.

| File | Key mappings |
| --- | --- |
| `epics.csv` | `Issue Key` → External issue ID; `Epic Name` → Epic Name |
| `stories.csv` | `Issue Key` → External issue ID; `Epic Link` → Epic Link (or Parent in team-managed projects) |
| `subtasks.csv` | `Parent` → Parent; `Issue Key` → External issue ID |

Do not map `Parent` on stories in a company-managed project; leave it empty. Subtasks must be imported after their parent stories.

## Status and assignment

- Every issue imports as `Done` because v1.0 is implemented. Reset to `To Do` if you want to simulate delivery.
- `Assignee` is intentionally empty so the import never fails on unknown users. Assign owners after import.
- Sprints are pre-filled as an initial plan; adjust after the first grooming session.

## Verification

After import:

- [ ] Nine epics exist.
- [ ] 56 stories/tasks are linked to epics.
- [ ] 10 subtasks are linked to CH-103, CH-121, CH-126, CH-130, CH-132, CH-145 and CH-149.
- [ ] Story points are visible.
- [ ] Six sprints contain the planned issues.
- [ ] Board columns match To Do, In Progress, In Review, Done.

If an import fails, see the troubleshooting section of [../JIRA_SETUP_GUIDE.md](../JIRA_SETUP_GUIDE.md).
