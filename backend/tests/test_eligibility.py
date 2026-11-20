"""Unit tests for the reusable eligibility engine (no database required)."""
from app.services.eligibility import evaluate


def make_student(**overrides):
    student = {
        "cgpa": 8.0,
        "backlogs": 0,
        "department": "Computer Science",
        "graduation_year": 2026,
        "has_resume": True,
    }
    student.update(overrides)
    return student


def make_job(**overrides):
    rules = {
        "min_cgpa": 7.0,
        "max_backlogs": 0,
        "allowed_branches": ["Computer Science", "Information Technology"],
        "graduation_year": 2026,
        "requires_resume": False,
    }
    rules.update(overrides)
    return {"eligibility": rules}


def test_eligible_student_passes_all_checks():
    result = evaluate(make_student(), make_job())
    assert result["eligible"] is True
    assert result["reasons"] == []
    assert {check["key"] for check in result["checks"]} == {
        "cgpa",
        "backlogs",
        "branch",
        "graduation_year",
    }


def test_low_cgpa_is_rejected_with_exact_reason():
    result = evaluate(make_student(cgpa=6.5), make_job(min_cgpa=7.5))
    assert result["eligible"] is False
    assert "CGPA 6.50 is below the minimum requirement of 7.50." in result["reasons"]
    cgpa_check = next(check for check in result["checks"] if check["key"] == "cgpa")
    assert cgpa_check["passed"] is False
    assert cgpa_check["actual"] == 6.5


def test_excess_backlogs_rejected():
    result = evaluate(make_student(backlogs=2), make_job(max_backlogs=0))
    assert result["eligible"] is False
    assert any("backlog" in reason for reason in result["reasons"])


def test_exactly_max_backlogs_is_eligible():
    result = evaluate(make_student(backlogs=2), make_job(max_backlogs=2))
    assert result["eligible"] is True


def test_branch_not_allowed_rejected():
    result = evaluate(
        make_student(department="Mechanical Engineering"),
        make_job(allowed_branches=["Computer Science"]),
    )
    assert result["eligible"] is False
    assert any("not in the eligible branches" in reason for reason in result["reasons"])


def test_empty_branch_list_means_all_branches():
    result = evaluate(
        make_student(department="Civil Engineering"), make_job(allowed_branches=[])
    )
    assert result["eligible"] is True
    branch = next(check for check in result["checks"] if check["key"] == "branch")
    assert branch["required"] == "All branches"


def test_wrong_graduation_year_rejected():
    result = evaluate(make_student(graduation_year=2027), make_job(graduation_year=2026))
    assert result["eligible"] is False
    assert any("Graduation year 2027" in reason for reason in result["reasons"])


def test_null_graduation_requirement_allows_any_year():
    result = evaluate(make_student(graduation_year=2028), make_job(graduation_year=None))
    assert result["eligible"] is True


def test_missing_resume_rejected_when_required():
    result = evaluate(
        make_student(has_resume=False), make_job(requires_resume=True)
    )
    assert result["eligible"] is False
    assert any("resume" in reason.lower() for reason in result["reasons"])


def test_multiple_failures_report_every_reason():
    result = evaluate(
        make_student(cgpa=5.0, backlogs=4, department="Civil Engineering"),
        make_job(min_cgpa=7.5, max_backlogs=1, allowed_branches=["Computer Science"]),
    )
    assert result["eligible"] is False
    assert len(result["reasons"]) == 3


def test_job_without_criteria_is_open_to_everyone():
    result = evaluate(make_student(cgpa=4.0), {"eligibility": None})
    assert result["eligible"] is True
    assert result["checks"] == []


def test_missing_student_is_not_eligible():
    result = evaluate(None, make_job())
    assert result["eligible"] is False
    assert result["reasons"] == ["Student profile not found."]


def test_model_like_objects_are_supported():
    class Obj:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    student = Obj(cgpa=9.0, backlogs=0, department="Information Technology", graduation_year=2026)
    criteria = Obj(
        min_cgpa=8.0,
        max_backlogs=0,
        allowed_branches=["Information Technology"],
        graduation_year=2026,
        requires_resume=False,
    )
    job = Obj(eligibility=criteria)
    assert evaluate(student, job)["eligible"] is True
