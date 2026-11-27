"""Application submission, tracking and status workflow."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import or_

from ..constants import APPLICATION_STATUSES
from ..extensions import db
from ..models import Application, Company, JobOpportunity, PlacementResult, Student
from ..services.eligibility import evaluate
from ..utils.auth import current_user, role_required
from ..utils.responses import ApiError, success
from ..utils.time import utcnow
from ..utils.validators import integer, one_of, pagination, string

bp = Blueprint("applications", __name__, url_prefix="/api/applications")

WITHDRAWABLE = ("Applied", "Under Review")


def _application_or_404(application_id: int) -> Application:
    application = db.session.get(Application, application_id)
    if application is None:
        raise ApiError("Application not found.", 404, "not_found")
    return application


def _assert_can_view(application: Application, user):
    if user.role == "admin":
        return
    if user.role == "student" and application.student_id == user.student.id:
        return
    if (
        user.role == "company"
        and application.job
        and application.job.company_id == user.company.id
    ):
        return
    raise ApiError("You cannot view this application.", 403, "forbidden")


@bp.post("")
@role_required("student")
def apply_to_job():
    user = current_user()
    student = user.student
    if student is None:
        raise ApiError("Complete your student profile before applying.", 422, "profile_missing")
    data = request.get_json(silent=True) or {}
    job_id = integer(data, "job_id", required=True)
    job = db.session.get(JobOpportunity, job_id)
    if job is None:
        raise ApiError("Job not found.", 404, "not_found")

    if job.status != "Open":
        raise ApiError("This opportunity is not accepting applications.", 409, "job_closed")
    if job.deadline < utcnow():
        raise ApiError("The application deadline has passed.", 409, "deadline_passed")

    existing = Application.query.filter_by(job_id=job.id, student_id=student.id).first()
    if existing:
        raise ApiError(
            "You have already applied to this opportunity.",
            409,
            "duplicate_application",
            {"application_id": existing.id, "status": existing.status},
        )

    eligibility = evaluate(student, job)
    if not eligibility["eligible"]:
        raise ApiError(
            "You are not eligible for this opportunity.",
            403,
            "not_eligible",
            {"reasons": eligibility["reasons"], "checks": eligibility["checks"]},
        )

    application = Application(
        job_id=job.id,
        student_id=student.id,
        status="Applied",
        cover_note=string(data, "cover_note", max_length=1000),
    )
    db.session.add(application)
    db.session.commit()
    return success(application.to_dict(), status=201)


@bp.get("")
@jwt_required()
def list_applications():
    user = current_user()
    page, per_page = pagination(request.args)
    query = Application.query.join(JobOpportunity)

    if user.role == "student":
        query = query.filter(Application.student_id == user.student.id)
    elif user.role == "company":
        query = query.filter(JobOpportunity.company_id == user.company.id)

    if request.args.get("status"):
        status = request.args["status"]
        if status not in APPLICATION_STATUSES:
            raise ApiError("Invalid application status filter.", 422, "validation_error")
        query = query.filter(Application.status == status)
    if request.args.get("job_id"):
        job_id = integer(request.args, "job_id", required=True, minimum=1)
        query = query.filter(Application.job_id == job_id)
    if request.args.get("company_id") and user.role == "admin":
        company_id = integer(request.args, "company_id", required=True, minimum=1)
        query = query.filter(JobOpportunity.company_id == company_id)

    department = request.args.get("department")
    search = request.args.get("q", "").strip()
    if department or (search and user.role != "student"):
        query = query.join(Student, Application.student_id == Student.id)
    if department:
        query = query.filter(Student.department == department)
    if search and user.role != "student":
        from ..models import User

        like = f"%{search}%"
        query = query.join(User, Student.user_id == User.id).filter(
            or_(User.full_name.ilike(like), User.email.ilike(like))
        )

    total = query.count()
    applications = (
        query.order_by(Application.applied_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    include_student = user.role in ("admin", "company")
    return success(
        [
            application.to_dict(include_student=include_student)
            for application in applications
        ],
        meta={
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": (total + per_page - 1) // per_page,
        },
    )


@bp.get("/<int:application_id>")
@jwt_required()
def get_application(application_id):
    application = _application_or_404(application_id)
    user = current_user()
    _assert_can_view(application, user)
    return success(application.to_dict(include_student=user.role != "student"))


@bp.patch("/<int:application_id>/status")
@role_required("admin", "company")
def update_status(application_id):
    application = _application_or_404(application_id)
    user = current_user()
    if user.role == "company" and application.job.company_id != user.company.id:
        raise ApiError("You can only update applications for your own jobs.", 403, "forbidden")

    data = request.get_json(silent=True) or {}
    new_status = one_of(data, "status", APPLICATION_STATUSES, required=True)
    old_status = application.status

    application.status = new_status
    application.recruiter_note = string(data, "recruiter_note", max_length=1000) or (
        application.recruiter_note
    )
    application.status_updated_at = utcnow()

    placement_created = None
    if new_status == "Selected":
        existing = PlacementResult.query.filter_by(
            student_id=application.student_id, job_id=application.job_id
        ).first()
        if existing is None:
            placement = PlacementResult(
                student_id=application.student_id,
                company_id=application.job.company_id,
                job_id=application.job_id,
                role_title=application.job.title,
                package_lpa=application.job.package_lpa,
                location=application.job.location,
                offer_date=utcnow().date(),
                is_published=True,
                notes=f"Generated when application #{application.id} was marked Selected.",
            )
            db.session.add(placement)
            placement_created = placement
    elif old_status == "Selected" and new_status != "Selected":
        # Keep placement records consistent with the application pipeline.
        stale = PlacementResult.query.filter_by(
            student_id=application.student_id, job_id=application.job_id
        ).first()
        if stale:
            db.session.delete(stale)

    db.session.commit()
    payload = application.to_dict()
    payload["placement"] = placement_created.to_dict() if placement_created else None
    return success(payload)


@bp.delete("/<int:application_id>")
@jwt_required()
def withdraw_application(application_id):
    application = _application_or_404(application_id)
    user = current_user()
    if user.role == "student":
        if application.student_id != user.student.id:
            raise ApiError("You can only withdraw your own applications.", 403, "forbidden")
        if application.status not in WITHDRAWABLE:
            raise ApiError(
                "Applications can only be withdrawn while they are Applied or Under Review.",
                409,
                "withdraw_not_allowed",
            )
    elif user.role == "company":
        if application.job.company_id != user.company.id:
            raise ApiError("You cannot delete this application.", 403, "forbidden")
    db.session.delete(application)
    db.session.commit()
    return success({"message": "Application withdrawn."})
