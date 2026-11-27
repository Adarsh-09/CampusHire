"""Dashboard statistics and reporting endpoints."""
from collections import Counter, defaultdict
from datetime import date, timedelta

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import extract, func

from ..constants import APPLICATION_STATUSES, DEPARTMENTS
from ..extensions import db
from ..models import Application, Company, JobOpportunity, PlacementResult, Student, User
from ..services.eligibility import evaluate
from ..utils.auth import current_user, role_required
from ..utils.responses import ApiError, success
from ..utils.time import utcnow

bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def _placed_student_ids():
    return {
        row[0]
        for row in db.session.query(PlacementResult.student_id)
        .filter(PlacementResult.is_published.is_(True))
        .distinct()
        .all()
    }


def _placement_metrics():
    rows = PlacementResult.query.filter(PlacementResult.is_published.is_(True)).all()
    packages = [float(row.package_lpa) for row in rows]
    placed = {row.student_id for row in rows}
    total_students = Student.query.count()
    return {
        "total_students": total_students,
        "placed_students": len(placed),
        "placement_rate": round(len(placed) / total_students * 100, 1) if total_students else 0,
        "total_offers": len(rows),
        "average_package": round(sum(packages) / len(packages), 2) if packages else 0,
        "highest_package": round(max(packages), 2) if packages else 0,
        "total_companies": Company.query.count(),
    }


def _monthly_placements(months=8):
    """Month-by-month offers for charting, computed portably in Python."""
    today = utcnow().date()
    buckets = []
    year, month = today.year, today.month
    for _ in range(months):
        buckets.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    buckets.reverse()

    counts = Counter()
    for placement in PlacementResult.query.filter(PlacementResult.is_published.is_(True)).all():
        counts[(placement.offer_date.year, placement.offer_date.month)] += 1

    labels = []
    for year, month in buckets:
        labels.append(
            {
                "key": f"{year}-{month:02d}",
                "label": date(year, month, 1).strftime("%b %y"),
                "count": counts.get((year, month), 0),
            }
        )
    return labels


@bp.get("/admin")
@role_required("admin")
def admin_overview():
    metrics = _placement_metrics()
    total_applications = Application.query.count()
    active_jobs = JobOpportunity.query.filter(
        JobOpportunity.status == "Open", JobOpportunity.deadline >= utcnow()
    ).count()

    by_status = {
        status: Application.query.filter_by(status=status).count()
        for status in APPLICATION_STATUSES
    }

    placed_ids = _placed_student_ids()
    department_stats = []
    for department in DEPARTMENTS:
        total = Student.query.filter_by(department=department).count()
        if total == 0:
            continue
        placed = (
            Student.query.filter(Student.department == department, Student.id.in_(placed_ids))
            .count()
        )
        department_stats.append(
            {
                "department": department,
                "total": total,
                "placed": placed,
                "rate": round(placed / total * 100, 1),
            }
        )

    recruiters = (
        db.session.query(
            Company.id,
            Company.name,
            Company.industry,
            func.count(PlacementResult.id).label("offers"),
            func.avg(PlacementResult.package_lpa).label("avg_package"),
            func.max(PlacementResult.package_lpa).label("top_package"),
        )
        .join(PlacementResult, PlacementResult.company_id == Company.id)
        .filter(PlacementResult.is_published.is_(True))
        .group_by(Company.id, Company.name, Company.industry)
        .order_by(func.count(PlacementResult.id).desc())
        .limit(6)
        .all()
    )

    recent_applications = (
        Application.query.order_by(Application.applied_at.desc()).limit(7).all()
    )

    return success(
        {
            "stats": {
                **metrics,
                "active_jobs": active_jobs,
                "total_applications": total_applications,
                "offers_accepted": metrics["total_offers"],
            },
            "applications_by_status": [
                {"status": status, "count": count} for status, count in by_status.items()
            ],
            "department_placements": department_stats,
            "monthly_placements": _monthly_placements(),
            "top_recruiters": [
                {
                    "id": row.id,
                    "name": row.name,
                    "industry": row.industry,
                    "offers": row.offers,
                    "avg_package": round(float(row.avg_package or 0), 2),
                    "top_package": float(row.top_package or 0),
                }
                for row in recruiters
            ],
            "recent_applications": [
                application.to_dict(include_job=True, include_student=True)
                for application in recent_applications
            ],
        }
    )


@bp.get("/student")
@role_required("student")
def student_overview():
    user = current_user()
    student = user.student
    applications = (
        Application.query.filter_by(student_id=student.id)
        .order_by(Application.applied_at.desc())
        .all()
    )
    by_status = {
        status: sum(1 for application in applications if application.status == status)
        for status in APPLICATION_STATUSES
    }

    open_jobs = (
        JobOpportunity.query.filter(
            JobOpportunity.status == "Open", JobOpportunity.deadline >= utcnow()
        )
        .order_by(JobOpportunity.package_lpa.desc())
        .all()
    )
    evaluated = [(job, evaluate(student, job)) for job in open_jobs]
    eligible_jobs = [(job, result) for job, result in evaluated if result["eligible"]]
    recommended = [
        {
            **job.to_dict(include_stats=False),
            "eligibility_result": result,
        }
        for job, result in eligible_jobs[:4]
    ]

    placement = student.placement
    return success(
        {
            "profile_completion": _completion(student),
            "stats": {
                "applications": len(applications),
                "in_progress": len(applications)
                - by_status["Selected"]
                - by_status["Rejected"],
                "interviews": by_status["Interview"] + by_status["Shortlisted"],
                "offers": by_status["Selected"],
                "eligible_jobs": len(eligible_jobs),
                "open_jobs": len(open_jobs),
            },
            "applications_by_status": [
                {"status": status, "count": count} for status, count in by_status.items()
            ],
            "recent_applications": [
                application.to_dict(include_student=False) for application in applications[:5]
            ],
            "recommended_jobs": recommended,
            "placement": placement.to_dict() if placement else None,
        }
    )


def _completion(student):
    fields = [
        bool(student.user.full_name),
        bool(student.user.phone),
        bool(student.enrollment_no),
        bool(student.department),
        float(student.cgpa or 0) > 0,
        bool(student.skills),
        bool(student.resume_path),
        bool(student.bio),
    ]
    return round(sum(1 for field in fields if field) / len(fields) * 100)


@bp.get("/company")
@role_required("company")
def company_overview():
    user = current_user()
    company = user.company
    jobs = company.jobs.all()
    job_ids = [job.id for job in jobs]
    applications = (
        Application.query.filter(Application.job_id.in_(job_ids)).all() if job_ids else []
    )
    by_status = Counter(application.status for application in applications)
    placements = company.placements.filter_by(is_published=True).all()

    return success(
        {
            "stats": {
                "total_jobs": len(jobs),
                "open_jobs": sum(1 for job in jobs if job.is_open),
                "total_applications": len(applications),
                "shortlisted": by_status["Shortlisted"],
                "interviews": by_status["Interview"],
                "selected": by_status["Selected"],
                "offers": len(placements),
                "average_package": round(
                    sum(float(p.package_lpa) for p in placements) / len(placements), 2
                )
                if placements
                else 0,
            },
            "funnel": [
                {"status": status, "count": by_status[status]}
                for status in APPLICATION_STATUSES
            ],
            "recent_applications": [
                application.to_dict(include_job=True, include_student=True)
                for application in sorted(
                    applications, key=lambda a: a.applied_at, reverse=True
                )[:6]
            ],
            "jobs": [job.to_dict(include_stats=True) for job in jobs[:6]],
        }
    )


@bp.get("/reports")
@role_required("admin")
def reports():
    """Detailed report data for CSV export and the analytics page."""
    academic_year = request.args.get("year")
    query = PlacementResult.query.filter(PlacementResult.is_published.is_(True))
    if academic_year:
        try:
            year_int = int(academic_year)
        except ValueError:
            raise ApiError("year must be an integer.", 422, "validation_error")
        query = query.filter(extract("year", PlacementResult.offer_date) == year_int)
    placements = query.all()

    packages = [float(placement.package_lpa) for placement in placements]
    bands = defaultdict(int)
    for package in packages:
        if package >= 20:
            bands["20+ LPA"] += 1
        elif package >= 12:
            bands["12–20 LPA"] += 1
        elif package >= 6:
            bands["6–12 LPA"] += 1
        else:
            bands["Below 6 LPA"] += 1

    departments = []
    for department in DEPARTMENTS:
        total = Student.query.filter_by(department=department).count()
        if not total:
            continue
        dept_placements = [p for p in placements if p.student.department == department]
        dept_packages = [float(p.package_lpa) for p in dept_placements]
        departments.append(
            {
                "department": department,
                "eligible_students": total,
                "placed": len({p.student_id for p in dept_placements}),
                "rate": round(len({p.student_id for p in dept_placements}) / total * 100, 1),
                "avg_package": round(sum(dept_packages) / len(dept_packages), 2)
                if dept_packages
                else 0,
            }
        )

    companies = {}
    for placement in placements:
        entry = companies.setdefault(
            placement.company.name,
            {"company": placement.company.name, "offers": 0, "packages": []},
        )
        entry["offers"] += 1
        entry["packages"].append(float(placement.package_lpa))
    company_rows = sorted(
        [
            {
                "company": entry["company"],
                "offers": entry["offers"],
                "avg_package": round(sum(entry["packages"]) / len(entry["packages"]), 2),
                "top_package": max(entry["packages"]),
            }
            for entry in companies.values()
        ],
        key=lambda row: row["offers"],
        reverse=True,
    )

    return success(
        {
            "summary": {
                "total_offers": len(placements),
                "students_placed": len({p.student_id for p in placements}),
                "average_package": round(sum(packages) / len(packages), 2) if packages else 0,
                "highest_package": max(packages) if packages else 0,
                "median_package": sorted(packages)[len(packages) // 2] if packages else 0,
            },
            "package_bands": [
                {"band": band, "count": count} for band, count in bands.items()
            ],
            "departments": departments,
            "companies": company_rows,
            "placements": [placement.to_dict() for placement in placements],
        }
    )
