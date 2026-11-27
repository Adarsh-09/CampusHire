"""Application workflow, duplicate prevention and placement tests."""
from helpers import auth, create_job, create_user


def test_student_applies_to_eligible_job(client, student_headers, job_id):
    response = client.post(
        "/api/applications", json={"job_id": job_id, "cover_note": "Excited!"}, headers=student_headers
    )
    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["status"] == "Applied"
    assert data["applied_at"]
    assert data["job"]["title"] == "Software Engineer"


def test_duplicate_application_blocked(client, student_headers, job_id):
    first = client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)
    assert first.status_code == 201
    second = client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)
    assert second.status_code == 409
    assert second.get_json()["error"]["code"] == "duplicate_application"


def test_ineligible_student_cannot_apply(app, client, student_headers, company_token):
    job = create_job(app, min_cgpa=9.5, max_backlogs=0)
    response = client.post("/api/applications", json={"job_id": job}, headers=student_headers)
    assert response.status_code == 403
    error = response.get_json()["error"]
    assert error["code"] == "not_eligible"
    assert any("CGPA" in reason for reason in error["details"]["reasons"])


def test_cannot_apply_after_deadline(app, client, student_headers, company_token):
    job = create_job(app, deadline_days=-1)
    response = client.post("/api/applications", json={"job_id": job}, headers=student_headers)
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "deadline_passed"


def test_cannot_apply_to_closed_job(app, client, student_headers, company_token):
    job = create_job(app, status="Closed")
    response = client.post("/api/applications", json={"job_id": job}, headers=student_headers)
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "job_closed"


def test_apply_requires_job_id(client, student_headers):
    response = client.post("/api/applications", json={}, headers=student_headers)
    assert response.status_code == 422


def test_company_only_sees_own_applicants(
    app, client, student_headers, company_headers, other_company_token, job_id
):
    client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)

    own = client.get("/api/applications", headers=company_headers)
    assert own.status_code == 200
    assert own.get_json()["meta"]["total"] == 1

    other = client.get("/api/applications", headers=auth(other_company_token))
    assert other.get_json()["meta"]["total"] == 0


def test_student_sees_only_own_applications(
    app, client, student_headers, other_student_token, job_id
):
    create_user(app, role="student", email="second@example.com", full_name="Second Student")
    client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)

    other_login = client.post(
        "/api/auth/login", json={"email": "second@example.com", "password": "Passw0rd1"}
    )
    other_headers = auth(other_login.get_json()["data"]["access_token"])
    response = client.get("/api/applications", headers=other_headers)
    assert response.get_json()["meta"]["total"] == 0


def test_company_updates_application_status(
    client, student_headers, company_headers, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]

    response = client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Shortlisted", "recruiter_note": "Great profile"},
        headers=company_headers,
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "Shortlisted"
    assert response.get_json()["data"]["recruiter_note"] == "Great profile"


def test_invalid_status_rejected(client, student_headers, company_headers, job_id):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Hired"},
        headers=company_headers,
    )
    assert response.status_code == 422


def test_selection_creates_placement_record(
    client, student_headers, company_headers, admin_headers, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Selected"},
        headers=company_headers,
    )
    assert response.status_code == 200
    placement = response.get_json()["data"]["placement"]
    assert placement is not None
    assert placement["package_lpa"] == 12.0
    assert placement["role_title"] == "Software Engineer"

    results = client.get("/api/placements", headers=student_headers)
    assert results.get_json()["meta"]["total"] == 1

    admin_view = client.get("/api/placements", headers=admin_headers)
    assert admin_view.get_json()["meta"]["total"] == 1


def test_company_cannot_update_other_companys_application(
    client, student_headers, company_headers, other_company_token, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Rejected"},
        headers=auth(other_company_token),
    )
    assert response.status_code == 403


def test_student_can_withdraw_early_application(client, student_headers, job_id):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.delete(f"/api/applications/{created['id']}", headers=student_headers)
    assert response.status_code == 200
    listing = client.get("/api/applications", headers=student_headers)
    assert listing.get_json()["meta"]["total"] == 0


def test_student_cannot_withdraw_after_shortlist(
    client, student_headers, company_headers, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Shortlisted"},
        headers=company_headers,
    )
    response = client.delete(f"/api/applications/{created['id']}", headers=student_headers)
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "withdraw_not_allowed"


def test_admin_can_delete_any_application(
    client, student_headers, admin_headers, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.delete(f"/api/applications/{created['id']}", headers=admin_headers)
    assert response.status_code == 200


def test_application_not_found(client, student_headers):
    response = client.get("/api/applications/9999", headers=student_headers)
    assert response.status_code == 404


def test_list_applications_combined_department_and_search_filters(
    client, student_headers, admin_headers, job_id
):
    client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)
    response = client.get(
        "/api/applications?department=Computer+Science&q=Asha",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.get_json()["meta"]["total"] == 1


def test_list_applications_invalid_job_id_rejected(client, admin_headers):
    response = client.get("/api/applications?job_id=not-an-id", headers=admin_headers)
    assert response.status_code == 422
