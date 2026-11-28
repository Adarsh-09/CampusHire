"""Role-based access control tests across every module."""
import pytest

from helpers import auth


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/api/students"),
        ("get", "/api/applications"),
        ("get", "/api/placements"),
        ("get", "/api/jobs"),
        ("get", "/api/companies"),
        ("get", "/api/analytics/admin"),
        ("get", "/api/analytics/student"),
        ("get", "/api/analytics/company"),
        ("get", "/api/auth/me"),
    ],
)
def test_endpoints_require_authentication(client, method, path):
    response = getattr(client, method)(path)
    assert response.status_code == 401


def test_invalid_token_rejected(client):
    response = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "invalid_token"


def test_student_cannot_access_admin_analytics(client, student_headers):
    assert client.get("/api/analytics/admin", headers=student_headers).status_code == 403


def test_company_cannot_access_admin_analytics(client, company_headers):
    assert client.get("/api/analytics/admin", headers=company_headers).status_code == 403


def test_student_cannot_access_company_analytics(client, student_headers):
    assert client.get("/api/analytics/company", headers=student_headers).status_code == 403


def test_admin_cannot_access_student_analytics(client, admin_headers):
    assert client.get("/api/analytics/student", headers=admin_headers).status_code == 403


def test_student_cannot_create_company(client, student_headers):
    response = client.post(
        "/api/companies",
        json={
            "name": "Nope",
            "industry": "X",
            "contact_name": "X",
            "contact_email": "x@x.com",
        },
        headers=student_headers,
    )
    assert response.status_code == 403


def test_company_cannot_create_student(client, company_headers):
    response = client.post("/api/students", json={}, headers=company_headers)
    assert response.status_code == 403


def test_company_cannot_view_random_student(client, company_headers, student_token):
    profile = client.get("/api/students/me", headers=auth(student_token)).get_json()["data"]
    response = client.get(f"/api/students/{profile['id']}", headers=company_headers)
    assert response.status_code == 403


def test_company_can_view_applicant_profile(
    client, student_headers, company_headers, job_id
):
    client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)
    profile = client.get("/api/students/me", headers=student_headers).get_json()["data"]
    response = client.get(f"/api/students/{profile['id']}", headers=company_headers)
    assert response.status_code == 200


def test_company_cannot_create_placement(client, company_headers):
    response = client.post("/api/placements", json={}, headers=company_headers)
    assert response.status_code == 403


def test_student_cannot_publish_placement(client, student_headers):
    response = client.post("/api/placements", json={}, headers=student_headers)
    assert response.status_code == 403


def test_student_cannot_update_application_status(
    client, student_headers, job_id
):
    created = client.post(
        "/api/applications", json={"job_id": job_id}, headers=student_headers
    ).get_json()["data"]
    response = client.patch(
        f"/api/applications/{created['id']}/status",
        json={"status": "Selected"},
        headers=student_headers,
    )
    assert response.status_code == 403


def test_student_cannot_view_other_students_resume(client, student_headers, other_student_token):
    profile = client.get("/api/students/me", headers=auth(other_student_token)).get_json()["data"]
    response = client.get(
        f"/api/students/{profile['id']}/resume", headers=student_headers
    )
    assert response.status_code == 403


def test_company_can_download_applicant_resume_only(
    client, student_headers, other_student_token, company_headers, job_id, resume_file
):
    import io

    client.post(
        "/api/students/me/resume",
        data={"resume": resume_file},
        content_type="multipart/form-data",
        headers=student_headers,
    )
    client.post("/api/applications", json={"job_id": job_id}, headers=student_headers)

    applicant = client.get("/api/students/me", headers=student_headers).get_json()["data"]
    ok_res = client.get(
        f"/api/students/{applicant['id']}/resume", headers=company_headers
    )
    assert ok_res.status_code == 200
    assert ok_res.data.startswith(b"%PDF")

    other_headers = auth(other_student_token)
    client.post(
        "/api/students/me/resume",
        data={"resume": (io.BytesIO(b"%PDF-1.4 other"), "other.pdf")},
        content_type="multipart/form-data",
        headers=other_headers,
    )
    non_applicant = client.get("/api/students/me", headers=other_headers).get_json()["data"]
    denied_res = client.get(
        f"/api/students/{non_applicant['id']}/resume", headers=company_headers
    )
    assert denied_res.status_code == 403
