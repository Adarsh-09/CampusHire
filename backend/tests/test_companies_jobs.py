"""Company and job management tests, including ownership rules."""
from datetime import timedelta

from app.utils.time import utcnow
from helpers import auth, create_job, create_user


def _job_payload(**overrides):
    payload = {
        "title": "Platform Engineer",
        "description": "Build and operate our platform services.",
        "responsibilities": ["Design APIs", "Improve reliability"],
        "job_type": "Full-time",
        "work_mode": "Hybrid",
        "location": "Bengaluru",
        "package_lpa": 15.5,
        "openings": 3,
        "deadline": (utcnow() + timedelta(days=14)).isoformat(),
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.5,
            "max_backlogs": 0,
            "allowed_branches": ["Computer Science", "Information Technology"],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Strong CS fundamentals.",
        },
    }
    payload.update(overrides)
    return payload


def test_admin_creates_company_with_login(client, admin_headers):
    response = client.post(
        "/api/companies",
        json={
            "name": "Nova Systems",
            "industry": "Software Product",
            "contact_name": "Kiran Rao",
            "contact_email": "kiran@nova.com",
            "contact_phone": "+91 9988776655",
            "location": "Bengaluru",
            "account_email": "talent@nova.com",
            "password": "NovaPass123",
        },
        headers=admin_headers,
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["name"] == "Nova Systems"

    login = client.post(
        "/api/auth/login",
        json={"email": "talent@nova.com", "password": "NovaPass123"},
    )
    assert login.status_code == 200
    assert login.get_json()["data"]["user"]["role"] == "company"


def test_company_cannot_be_created_by_student(client, student_headers):
    response = client.post(
        "/api/companies",
        json={
            "name": "Rogue",
            "industry": "Software",
            "contact_name": "X",
            "contact_email": "x@rogue.com",
        },
        headers=student_headers,
    )
    assert response.status_code == 403


def test_company_updates_own_profile(client, company_headers):
    response = client.put(
        "/api/companies/me",
        json={"description": "Updated description", "location": "Pune"},
        headers=company_headers,
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["location"] == "Pune"


def test_company_cannot_update_other_company(
    client, company_headers, other_company_token
):
    other = client.get("/api/companies/me", headers=auth(other_company_token)).get_json()["data"]
    response = client.put(
        f"/api/companies/{other['id']}",
        json={"location": "Hacked"},
        headers=company_headers,
    )
    assert response.status_code == 403


def test_company_creates_job_with_eligibility(client, company_headers):
    response = client.post("/api/jobs", json=_job_payload(), headers=company_headers)
    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["title"] == "Platform Engineer"
    assert data["eligibility"]["min_cgpa"] == 7.5
    assert data["eligibility"]["allowed_branches"] == [
        "Computer Science",
        "Information Technology",
    ]
    assert data["is_open"] is True


def test_job_validation_rejects_negative_package(client, company_headers):
    response = client.post(
        "/api/jobs", json=_job_payload(package_lpa=-2), headers=company_headers
    )
    assert response.status_code == 422


def test_job_validation_rejects_unknown_branch(client, company_headers):
    payload = _job_payload()
    payload["eligibility"]["allowed_branches"] = ["Wizardry"]
    response = client.post("/api/jobs", json=payload, headers=company_headers)
    assert response.status_code == 422


def test_job_requires_deadline(client, company_headers):
    payload = _job_payload()
    payload.pop("deadline")
    response = client.post("/api/jobs", json=payload, headers=company_headers)
    assert response.status_code == 422


def test_student_cannot_create_job(client, student_headers):
    response = client.post("/api/jobs", json=_job_payload(), headers=student_headers)
    assert response.status_code == 403


def test_job_update_and_delete_by_owner(client, company_headers, job_id):
    update = client.put(
        f"/api/jobs/{job_id}",
        json={"openings": 5, "status": "Closed"},
        headers=company_headers,
    )
    assert update.status_code == 200
    assert update.get_json()["data"]["openings"] == 5
    assert update.get_json()["data"]["status"] == "Closed"

    delete = client.delete(f"/api/jobs/{job_id}", headers=company_headers)
    assert delete.status_code == 200


def test_other_company_cannot_edit_job(client, other_company_token, job_id):
    response = client.put(
        f"/api/jobs/{job_id}",
        json={"openings": 99},
        headers=auth(other_company_token),
    )
    assert response.status_code == 403


def test_eligible_students_endpoint_shows_reasons(
    app, client, company_headers, job_id, student_token
):
    create_user(
        app,
        role="student",
        email="lowcgpa@example.com",
        full_name="Low CGPA",
        cgpa=5.0,
        department="Computer Science",
    )
    response = client.get(
        f"/api/jobs/{job_id}/eligible-students", headers=company_headers
    )
    assert response.status_code == 200
    results = response.get_json()["data"]
    assert len(results) == 2
    low = next(row for row in results if row["student"]["name"] == "Low CGPA")
    assert low["eligibility"]["eligible"] is False
    assert any("CGPA" in reason for reason in low["eligibility"]["reasons"])


def test_other_company_cannot_view_eligible_students(
    client, other_company_token, job_id
):
    response = client.get(
        f"/api/jobs/{job_id}/eligible-students", headers=auth(other_company_token)
    )
    assert response.status_code == 403


def test_students_only_see_non_draft_jobs(app, client, student_headers, company_token):
    create_user(app, role="company", email="hr@beta.com", full_name="Beta Corp")
    draft = create_job(app, "hr@beta.com", title="Draft Role", status="Draft")
    open_job = create_job(app, "hr@beta.com", title="Open Role", status="Open")
    response = client.get("/api/jobs", headers=student_headers)
    ids = [job["id"] for job in response.get_json()["data"]]
    assert draft not in ids
    assert open_job in ids


def test_students_cannot_see_applicants(client, student_headers, job_id):
    response = client.get(f"/api/jobs/{job_id}/applicants", headers=student_headers)
    assert response.status_code == 403


def test_jobs_ordered_open_first_and_clear_additional_requirements(
    app, client, company_headers
):
    closed_id = create_job(app, title="Closed Role", status="Closed", deadline_days=2)
    open_id = create_job(app, title="Open Role", status="Open", deadline_days=10)

    listing = client.get("/api/jobs", headers=company_headers)
    assert listing.status_code == 200
    ids = [job["id"] for job in listing.get_json()["data"]]
    assert ids.index(open_id) < ids.index(closed_id)

    cleared = client.put(
        f"/api/jobs/{open_id}",
        json={"eligibility": {"additional_requirements": ""}},
        headers=company_headers,
    )
    assert cleared.status_code == 200
    assert cleared.get_json()["data"]["eligibility"]["additional_requirements"] is None

    bad_filter = client.get("/api/jobs?company_id=abc", headers=company_headers)
    assert bad_filter.status_code == 422
