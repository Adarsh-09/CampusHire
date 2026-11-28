"""Student management endpoints."""
import os

from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required
from sqlalchemy import or_, select

from ..constants import DEPARTMENTS
from ..extensions import db
from ..models import Application, JobOpportunity, PlacementResult, Student, User
from ..services.eligibility import evaluate
from ..utils.auth import current_user, role_required
from ..utils.responses import ApiError, success
from ..utils.uploads import delete_resume, save_resume
from ..utils.validators import (
    email as validate_email,
    integer,
    number,
    pagination,
    password as validate_password,
    phone as validate_phone,
    string,
    string_list,
)

bp = Blueprint("students", __name__, url_prefix="/api/students")


def _student_or_404(student_id: int) -> Student:
    student = db.session.get(Student, student_id)
    if student is None:
        raise ApiError("Student not found.", 404, "not_found")
    return student


def _assert_can_view_student(student: Student, user: User, denial_message: str) -> None:
    """Enforce student-self and company-applicant access boundaries."""
    if user.role == "student" and student.user_id != user.id:
        raise ApiError(denial_message, 403, "forbidden")
    if user.role == "company":
        # Companies may only access students who applied to one of their jobs.
        if user.company is None:
            raise ApiError(denial_message, 403, "forbidden")
        allowed = (
            Application.query.join(JobOpportunity)
            .filter(
                Application.student_id == student.id,
                JobOpportunity.company_id == user.company.id,
            )
            .first()
        )
        if not allowed:
            raise ApiError(denial_message, 403, "forbidden")


def _apply_academic_fields(student: Student, data: dict, *, require_all=False):
    """Validate and assign profile fields. Shared by admin and self-service."""
    if require_all or "department" in data:
        department = string(data, "department", required=require_all, max_length=80)
        if department and department not in DEPARTMENTS:
            raise ApiError("Select a valid department.", 422, "validation_error")
        if department:
            student.department = department
    if require_all or "cgpa" in data:
        cgpa = number(data, "cgpa", required=require_all, minimum=0, maximum=10)
        if cgpa is not None:
            student.cgpa = cgpa
    if require_all or "backlogs" in data:
        backlogs = integer(
            data, "backlogs", required=require_all, minimum=0, maximum=50
        )
        if backlogs is not None:
            student.backlogs = backlogs
    if require_all or "graduation_year" in data:
        year = integer(
            data,
            "graduation_year",
            required=require_all,
            minimum=2020,
            maximum=2035,
        )
        if year is not None:
            student.graduation_year = year
    if "enrollment_no" in data:
        enrollment_no = string(data, "enrollment_no", required=True, max_length=30)
        clash = Student.query.filter(
            Student.enrollment_no == enrollment_no, Student.id != student.id
        ).first()
        if clash:
            raise ApiError("This enrollment number is already in use.", 409, "enrollment_taken")
        student.enrollment_no = enrollment_no
    if "skills" in data:
        student.skills = string_list(data, "skills") or []
    for field in ("bio", "linkedin_url"):
        if field in data:
            limit = 500 if field == "bio" else 255
            setattr(student, field, string(data, field, max_length=limit))
    if "phone" in data:
        student.user.phone = validate_phone(data, required=False)


@bp.get("")
@role_required("admin")
def list_students():
    page, per_page = pagination(request.args)
    query = Student.query.join(User)

    search = request.args.get("q", "").strip()
    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(
                User.full_name.ilike(like),
                User.email.ilike(like),
                Student.enrollment_no.ilike(like),
            )
        )
    department = (request.args.get("department") or request.args.get("branch") or "").strip()
    if department:
        query = query.filter(Student.department == department)
    if request.args.get("graduation_year"):
        try:
            query = query.filter(Student.graduation_year == int(request.args["graduation_year"]))
        except ValueError:
            raise ApiError("graduation_year must be an integer.", 422, "validation_error")
    placed = request.args.get("placed")
    if placed is not None and placed != "":
        if placed not in ("true", "false"):
            raise ApiError("placed must be 'true' or 'false'.", 422, "validation_error")
        placed_ids = select(PlacementResult.student_id).where(
            PlacementResult.is_published.is_(True)
        )
        if placed == "true":
            query = query.filter(Student.id.in_(placed_ids))
        else:
            query = query.filter(~Student.id.in_(placed_ids))

    total = query.count()
    students = (
        query.order_by(User.full_name).offset((page - 1) * per_page).limit(per_page).all()
    )

    job = None
    job_id = request.args.get("job_id")
    if job_id:
        parsed_job_id = integer(request.args, "job_id", required=True, minimum=1)
        job = db.session.get(JobOpportunity, parsed_job_id)
        if job is None:
            raise ApiError("Job not found.", 404, "not_found")

    payload = []
    for student in students:
        item = student.to_dict(include_stats=True)
        if job:
            item["eligibility"] = evaluate(student, job)
        payload.append(item)

    return success(
        payload,
        meta={
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": (total + per_page - 1) // per_page,
        },
    )


@bp.get("/me")
@role_required("student")
def get_my_profile():
    user = current_user()
    student = user.student
    if student is None:
        raise ApiError("Student profile is missing.", 404, "not_found")
    data = student.to_dict(include_stats=True)
    data["profile_completion"] = _profile_completion(student)
    return success(data)


@bp.put("/me")
@role_required("student")
def update_my_profile():
    student = current_user().student
    if student is None:
        raise ApiError("Student profile is missing.", 404, "not_found")
    data = request.get_json(silent=True) or {}
    _apply_academic_fields(student, data)
    if "full_name" in data:
        student.user.full_name = string(data, "full_name", required=True, max_length=120)
    db.session.commit()
    return success(student.to_dict(include_stats=True))


def _profile_completion(student: Student) -> int:
    fields = [
        bool(student.user.full_name),
        bool(student.user.email),
        bool(student.user.phone),
        bool(student.enrollment_no),
        bool(student.department),
        student.cgpa is not None and float(student.cgpa) > 0,
        bool(student.skills),
        bool(student.resume_path),
        bool(student.bio),
    ]
    return round(sum(1 for f in fields if f) / len(fields) * 100)


@bp.post("")
@role_required("admin")
def create_student():
    data = request.get_json(silent=True) or {}
    account_email = validate_email(data, "email")
    full_name = string(data, "full_name", required=True, max_length=120)
    enrollment_no = string(data, "enrollment_no", required=True, max_length=30)
    if User.query.filter(db.func.lower(User.email) == account_email).first():
        raise ApiError("An account with this email already exists.", 409, "email_taken")
    if Student.query.filter_by(enrollment_no=enrollment_no).first():
        raise ApiError("This enrollment number is already registered.", 409, "enrollment_taken")

    raw_password = data.get("password") or "Student@123"
    if data.get("password"):
        validate_password(data, "password")

    user = User(
        email=account_email,
        role="student",
        full_name=full_name,
        phone=validate_phone(data, required=False),
    )
    user.set_password(raw_password)
    db.session.add(user)
    db.session.flush()

    student = Student(
        user_id=user.id,
        enrollment_no=enrollment_no,
        department=string(data, "department", required=True, max_length=80),
        cgpa=number(data, "cgpa", required=True, minimum=0, maximum=10),
        backlogs=integer(data, "backlogs", default=0, minimum=0, maximum=50),
        graduation_year=integer(
            data, "graduation_year", required=True, minimum=2020, maximum=2035
        ),
        skills=string_list(data, "skills") or [],
        bio=string(data, "bio", max_length=500),
    )
    if student.department not in DEPARTMENTS:
        raise ApiError("Select a valid department.", 422, "validation_error")
    db.session.add(student)
    db.session.commit()
    return success(student.to_dict(include_stats=True), status=201)


@bp.get("/<int:student_id>")
@jwt_required()
def get_student(student_id):
    student = _student_or_404(student_id)
    user = current_user()
    if user.role == "student":
        _assert_can_view_student(student, user, "You can only view your own profile.")
    elif user.role == "company":
        _assert_can_view_student(student, user, "You cannot view this student's profile.")
    data = student.to_dict(include_stats=True)
    data["profile_completion"] = _profile_completion(student)
    return success(data)


@bp.put("/<int:student_id>")
@role_required("admin")
def update_student(student_id):
    student = _student_or_404(student_id)
    data = request.get_json(silent=True) or {}
    if "full_name" in data:
        student.user.full_name = string(data, "full_name", required=True, max_length=120)
    if "email" in data:
        new_email = validate_email(data, "email")
        clash = User.query.filter(
            db.func.lower(User.email) == new_email, User.id != student.user_id
        ).first()
        if clash:
            raise ApiError("An account with this email already exists.", 409, "email_taken")
        student.user.email = new_email
    _apply_academic_fields(student, data)
    db.session.commit()
    return success(student.to_dict(include_stats=True))


@bp.delete("/<int:student_id>")
@role_required("admin")
def delete_student(student_id):
    student = _student_or_404(student_id)
    delete_resume(student.resume_path)
    db.session.delete(student.user)
    db.session.commit()
    return success({"message": "Student record deleted."})


@bp.post("/me/resume")
@role_required("student")
def upload_my_resume():
    student = current_user().student
    if student is None:
        raise ApiError("Student profile is missing.", 404, "not_found")
    original, stored, absolute = save_resume(request.files.get("resume"))
    old_path = student.resume_path
    student.resume_filename = original
    student.resume_path = absolute
    from ..utils.time import utcnow

    student.resume_uploaded_at = utcnow()
    db.session.commit()
    if old_path and old_path != absolute:
        delete_resume(old_path)
    return success(
        {
            "resume_filename": student.resume_filename,
            "resume_uploaded_at": student.resume_uploaded_at.isoformat() + "Z",
            "has_resume": True,
        },
        status=201,
    )


@bp.get("/<int:student_id>/resume")
@jwt_required()
def download_resume(student_id):
    student = _student_or_404(student_id)
    user = current_user()
    if user.role == "student":
        _assert_can_view_student(student, user, "You can only download your own resume.")
    elif user.role == "company":
        _assert_can_view_student(student, user, "You cannot download this resume.")
    if not student.resume_path or not os.path.exists(student.resume_path):
        raise ApiError("No resume has been uploaded.", 404, "not_found")
    return send_file(
        student.resume_path,
        as_attachment=True,
        download_name=student.resume_filename or "resume.pdf",
    )
