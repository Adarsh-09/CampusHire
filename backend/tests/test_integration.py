"""End-to-end API integration: admin -> company -> student -> selection."""
import io

from datetime import timedelta

from app.utils.time import utcnow
from helpers import auth, create_user


def test_full_placement_workflow(app, client):
    # 1. Admin signs in.
    create_user(app, role="admin", email="admin@example.com")
    admin = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "Passw0rd1"},
    )
    assert admin.status_code == 200
    admin_headers = auth(admin.get_json()["data"]["access_token"])

    # 2. Admin registers a recruiting company with its own login.
    company_response = client.post(
        "/api/companies",
        json={
            "name": "Quantum Labs",
            "industry": "Deep Tech",
            "contact_name": "Riya Sen",
            "contact_email": "riya@quantumlabs.com",
            "location": "Bengaluru",
            "account_email": "careers@quantumlabs.com",
            "password": "Quantum123",
        },
        headers=admin_headers,
    )
    assert company_response.status_code == 201
    company_id = company_response.get_json()["data"]["id"]

    # 3. Company signs in and posts a job.
    company_login = client.post(
        "/api/auth/login",
        json={"email": "careers@quantumlabs.com", "password": "Quantum123"},
    )
    assert company_login.status_code == 200
    company_headers = auth(company_login.get_json()["data"]["access_token"])

    job_response = client.post(
        "/api/jobs",
        json={
            "company_id": company_id,
            "title": "Graduate Software Engineer",
            "description": "Join our quantum software team.",
            "responsibilities": ["Build simulations", "Write tests"],
            "job_type": "Full-time",
            "work_mode": "On-campus",
            "location": "Bengaluru",
            "package_lpa": 20.0,
            "openings": 2,
            "deadline": (utcnow() + timedelta(days=20)).isoformat(),
            "status": "Open",
            "eligibility": {
                "min_cgpa": 8.0,
                "max_backlogs": 0,
                "allowed_branches": ["Computer Science", "Information Technology"],
                "graduation_year": 2026,
                "requires_resume": True,
                "additional_requirements": "Strong algorithms background.",
            },
        },
        headers=company_headers,
    )
    assert job_response.status_code == 201
    job_id = job_response.get_json()["data"]["id"]

    # 4. A new student registers, uploads a resume and checks eligibility.
    register = client.post(
        "/api/auth/register",
        json={
            "role": "student",
            "full_name": "Karan Malhotra",
            "email": "karan@student.example.com",
            "password": "Karan1234",
            "enrollment_no": "CS21B777",
            "department": "Computer Science",
            "cgpa": 8.7,
            "backlogs": 0,
            "graduation_year": 2026,
        },
    )
    assert register.status_code == 201
    student_headers = auth(register.get_json()["data"]["access_token"])
    student_id = register.get_json()["data"]["user"]["profile"]["id"]

    upload = client.post(
        "/api/students/me/resume",
        data={"resume": (io.BytesIO(b"%PDF-1.4 integration resume"), "karan.pdf")},
        content_type="multipart/form-data",
        headers=student_headers,
    )
    assert upload.status_code == 201

    eligibility = client.get(
        f"/api/eligibility/me?job_id={job_id}", headers=student_headers
    )
    assert eligibility.status_code == 200
    assert eligibility.get_json()["data"]["eligible"] is True

    # 5. Student applies.
    application = client.post(
        "/api/applications",
        json={"job_id": job_id, "cover_note": "I would love to join."},
        headers=student_headers,
    )
    assert application.status_code == 201
    application_id = application.get_json()["data"]["id"]

    # 6. Duplicate is blocked.
    duplicate = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    )
    assert duplicate.status_code == 409

    # 7. Company reviews applicants and moves the candidate through the funnel.
    applicants = client.get(
        f"/api/jobs/{job_id}/applicants", headers=company_headers
    )
    assert len(applicants.get_json()["data"]) == 1

    for status in ("Under Review", "Shortlisted", "Interview", "Selected"):
        update = client.patch(
            f"/api/applications/{application_id}/status",
            json={"status": status, "recruiter_note": f"Moved to {status}."},
            headers=company_headers,
        )
        assert update.status_code == 200
        assert update.get_json()["data"]["status"] == status

    placement = update.get_json()["data"]["placement"]
    assert placement["package_lpa"] == 20.0

    # 8. Results are visible to the student, admin analytics and reports.
    student_results = client.get("/api/placements", headers=student_headers)
    assert student_results.get_json()["meta"]["total"] == 1

    admin_dashboard = client.get("/api/analytics/admin", headers=admin_headers)
    assert admin_dashboard.status_code == 200
    stats = admin_dashboard.get_json()["data"]["stats"]
    assert stats["placed_students"] >= 1
    assert stats["highest_package"] >= 20.0

    reports = client.get("/api/analytics/reports", headers=admin_headers)
    assert reports.status_code == 200
    assert any(row["company"] == "Quantum Labs" for row in reports.get_json()["data"]["companies"])

    # 9. Company dashboard reflects the offer.
    company_dashboard = client.get("/api/analytics/company", headers=company_headers)
    assert company_dashboard.get_json()["data"]["stats"]["offers"] == 1

    # 10. Student dashboard reflects the offer.
    student_dashboard = client.get("/api/analytics/student", headers=student_headers)
    assert student_dashboard.get_json()["data"]["placement"] is not None
    assert student_dashboard.get_json()["data"]["stats"]["offers"] == 1

    # 11. Admin can delete the placement, and it disappears for the student.
    delete = client.delete(f"/api/placements/{placement['id']}", headers=admin_headers)
    assert delete.status_code == 200
    assert client.get("/api/placements", headers=student_headers).get_json()["meta"]["total"] == 0

    # 12. Unpublished draft placements stay hidden from metrics, reports, and student status.
    draft = client.post(
        "/api/placements",
        json={
            "student_id": student_id,
            "job_id": job_id,
            "role_title": "Graduate Software Engineer",
            "package_lpa": 20.0,
            "is_published": False,
        },
        headers=admin_headers,
    )
    assert draft.status_code == 201
    draft_id = draft.get_json()["data"]["id"]

    draft_admin = client.get("/api/analytics/admin", headers=admin_headers).get_json()["data"]
    assert draft_admin["stats"]["placed_students"] == 0
    assert draft_admin["top_recruiters"] == []
    draft_reports = client.get("/api/analytics/reports", headers=admin_headers).get_json()["data"]
    assert draft_reports["summary"]["total_offers"] == 0
    student_rec = client.get(f"/api/students/{student_id}", headers=admin_headers).get_json()["data"]
    assert student_rec["is_placed"] is False

    # Publishing exposes the record across analytics and student status.
    publish = client.put(
        f"/api/placements/{draft_id}",
        json={"is_published": True},
        headers=admin_headers,
    )
    assert publish.status_code == 200
    pub_admin = client.get("/api/analytics/admin", headers=admin_headers).get_json()["data"]
    assert pub_admin["stats"]["placed_students"] == 1
    assert len(pub_admin["top_recruiters"]) == 1
