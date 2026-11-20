"""Reusable eligibility engine.

The engine is deliberately free of Flask/database dependencies so it can be
unit-tested in isolation and reused by the API, seed scripts and reports.

``evaluate`` accepts either SQLAlchemy model instances or plain dictionaries,
which keeps it usable in tests, background jobs and future services.
"""


def _value(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _as_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def evaluate(student, job) -> dict:
    """Evaluate a student against a job's eligibility criteria.

    Returns::

        {
          "eligible": bool,
          "reasons": ["CGPA 6.50 is below ..."],
          "checks": [
             {"key": "cgpa", "label": "Minimum CGPA", "required": 7.5,
              "actual": 6.5, "passed": False, "message": "..."}
          ]
        }

    A missing eligibility record means the job is open to everyone with a
    complete-enough profile (we still verify the student exists).
    """
    if student is None:
        return {
            "eligible": False,
            "reasons": ["Student profile not found."],
            "checks": [],
        }

    criteria = _value(job, "eligibility") if job is not None else None
    checks = []

    def add_check(key, label, required, actual, passed, message):
        checks.append(
            {
                "key": key,
                "label": label,
                "required": required,
                "actual": actual,
                "passed": passed,
                "message": message,
            }
        )

    if criteria is not None:
        cgpa = round(_as_float(_value(student, "cgpa")), 2)
        min_cgpa = round(_as_float(_value(criteria, "min_cgpa")), 2)
        passed = cgpa >= min_cgpa
        add_check(
            "cgpa",
            "Minimum CGPA",
            min_cgpa,
            cgpa,
            passed,
            f"CGPA {cgpa:.2f} is below the minimum requirement of {min_cgpa:.2f}."
            if not passed
            else f"CGPA {cgpa:.2f} meets the minimum of {min_cgpa:.2f}.",
        )

        backlogs = _as_int(_value(student, "backlogs"))
        max_backlogs = _as_int(_value(criteria, "max_backlogs"))
        passed = backlogs <= max_backlogs
        if passed:
            backlog_message = (
                f"{backlogs} backlog(s) within the allowed maximum of {max_backlogs}."
            )
        else:
            backlog_message = (
                f"{backlogs} backlog(s) exceed the allowed maximum of {max_backlogs}."
            )
        add_check(
            "backlogs",
            "Maximum Backlogs",
            max_backlogs,
            backlogs,
            passed,
            backlog_message,
        )

        allowed_branches = _value(criteria, "allowed_branches") or []
        department = (_value(student, "department") or "").strip()
        if allowed_branches:
            passed = department in allowed_branches
            branch_message = (
                f"{department} is an eligible branch."
                if passed
                else f"Branch '{department}' is not in the eligible branches "
                f"({', '.join(allowed_branches)})."
            )
            add_check(
                "branch",
                "Eligible Branch",
                allowed_branches,
                department,
                passed,
                branch_message,
            )
        else:
            add_check(
                "branch",
                "Eligible Branch",
                "All branches",
                department,
                True,
                "Open to all branches.",
            )

        required_year = _value(criteria, "graduation_year")
        if required_year:
            actual_year = _as_int(_value(student, "graduation_year"), 0)
            passed = actual_year == _as_int(required_year)
            add_check(
                "graduation_year",
                "Graduation Year",
                _as_int(required_year),
                actual_year,
                passed,
                f"Graduation year {actual_year} matches the required {_as_int(required_year)}."
                if passed
                else f"Graduation year {actual_year} does not match the required "
                f"{_as_int(required_year)}.",
            )

        if _value(criteria, "requires_resume", False):
            uploaded = _value(student, "has_resume")
            if uploaded is None:
                uploaded = bool(_value(student, "resume_path"))
            passed = bool(uploaded)
            add_check(
                "resume",
                "Resume Uploaded",
                "Required",
                "Uploaded" if passed else "Not uploaded",
                passed,
                "Resume is uploaded."
                if passed
                else "A resume upload is required before applying to this role.",
            )

    reasons = [check["message"] for check in checks if not check["passed"]]
    return {"eligible": len(reasons) == 0, "reasons": reasons, "checks": checks}


def evaluate_many(students, job) -> list:
    """Evaluate a collection, returning ``[(student, result)]`` pairs."""
    return [(student, evaluate(student, job)) for student in students]
