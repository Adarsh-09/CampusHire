"""Factories shared by API tests."""
from datetime import timedelta

from app.extensions import db
from app.models import (
    Company,
    EligibilityCriteria,
    JobOpportunity,
    Student,
    User,
)
from app.utils.time import utcnow


def login(client, email, password="Passw0rd1"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.get_json()
    return response.get_json()["data"]["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def create_user(
    app,
    *,
    role="student",
    email=None,
    password="Passw0rd1",
    full_name=None,
    phone="+91 9876543210",
    is_active=True,
    cgpa=8.5,
    backlogs=0,
    department="Computer Science",
):
    email = email or f"{role}@example.com"
    user = User(
        email=email,
        role=role,
        full_name=full_name or role.title(),
        phone=phone,
        is_active=is_active,
    )
    user.set_password(password)
    with app.app_context():
        db.session.add(user)
        db.session.flush()
        if role == "student":
            db.session.add(
                Student(
                    user_id=user.id,
                    enrollment_no=f"EN{user.id:03d}",
                    department=department,
                    cgpa=cgpa,
                    backlogs=backlogs,
                    graduation_year=2026,
                    skills=["Python", "React"],
                )
            )
        elif role == "company":
            db.session.add(
                Company(
                    user_id=user.id,
                    name=full_name or "Acme Corp",
                    industry="Software",
                    contact_name=full_name or "Acme Contact",
                    contact_email=email,
                    recruitment_status="Actively Hiring",
                )
            )
        db.session.commit()
    return user


def create_job(
    app,
    company_email="hr@acme.com",
    *,
    title="Software Engineer",
    status="Open",
    deadline_days=10,
    min_cgpa=7.0,
    max_backlogs=0,
    branches=None,
    graduation_year=2026,
    requires_resume=False,
    package_lpa=12.0,
):
    with app.app_context():
        user = User.query.filter_by(email=company_email).first()
        job = JobOpportunity(
            company_id=user.company.id,
            title=title,
            description="Build great software with a collaborative team.",
            responsibilities=["Ship features", "Write tests"],
            job_type="Full-time",
            work_mode="On-campus",
            location="Bengaluru",
            package_lpa=package_lpa,
            openings=2,
            deadline=utcnow() + timedelta(days=deadline_days),
            status=status,
        )
        job.eligibility = EligibilityCriteria(
            min_cgpa=min_cgpa,
            max_backlogs=max_backlogs,
            allowed_branches=branches if branches is not None else ["Computer Science"],
            graduation_year=graduation_year,
            requires_resume=requires_resume,
            additional_requirements="Strong fundamentals.",
        )
        db.session.add(job)
        db.session.commit()
        return job.id
