"""Student management and profile validation tests."""
import io

from helpers import auth, create_user


def test_admin_lists_students(client, admin_headers, student_token):
    response = client.get("/api/students", headers=admin_headers)
    assert response.status_code == 200
    body = response.get_json()
    assert body["meta"]["total"] == 1
    assert body["data"][0]["name"] == "Asha Student"


def test_student_cannot_list_all_students(client, student_headers):
    response = client.get("/api/students", headers=student_headers)
    assert response.status_code == 403


def test_admin_creates_student(client, admin_headers):
    response = client.post(
        "/api/students",
        json={
            "full_name": "New Student",
            "email": "new@example.com",
            "enrollment_no": "CS22B123",
            "department": "Information Technology",
            "cgpa": 7.9,
            "backlogs": 1,
            "graduation_year": 2027,
            "skills": ["Java", "SQL"],
        },
        headers=admin_headers,
    )
    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["enrollment_no"] == "CS22B123"
    assert data["skills"] == ["Java", "SQL"]


def test_admin_cannot_create_student_with_invalid_cgpa(client, admin_headers):
    response = client.post(
        "/api/students",
        json={
            "full_name": "Bad CGPA",
            "email": "bad@example.com",
            "enrollment_no": "CS22B999",
            "department": "Computer Science",
            "cgpa": 12.5,
            "graduation_year": 2026,
        },
        headers=admin_headers,
    )
    assert response.status_code == 422


def test_student_updates_own_profile(client, student_headers):
    response = client.put(
        "/api/students/me",
        json={"cgpa": 9.1, "backlogs": 0, "skills": ["Python", "Docker", "AWS"]},
        headers=student_headers,
    )
    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["cgpa"] == 9.1
    assert "AWS" in data["skills"]


def test_student_cannot_update_another_student(
    client, student_headers, other_student_token
):
    response = client.put(
        "/api/students/me", json={"cgpa": 5.0}, headers=auth(other_student_token)
    )
    # Updates only the caller's own profile, never the first student.
    assert response.status_code == 200
    check = client.get("/api/students/me", headers=student_headers)
    assert check.get_json()["data"]["cgpa"] == 8.5


def test_profile_completion_reported(client, student_headers):
    response = client.get("/api/students/me", headers=student_headers)
    assert response.status_code == 200
    assert 0 <= response.get_json()["data"]["profile_completion"] <= 100


def test_duplicate_enrollment_rejected_on_create(client, admin_headers, student_token):
    existing = client.get("/api/students", headers=admin_headers).get_json()["data"][0]
    response = client.post(
        "/api/students",
        json={
            "full_name": "Clone",
            "email": "clone@example.com",
            "enrollment_no": existing["enrollment_no"],
            "department": "Computer Science",
            "cgpa": 7.0,
            "graduation_year": 2026,
        },
        headers=admin_headers,
    )
    assert response.status_code == 409


def test_admin_deletes_student(client, admin_headers, student_token):
    listing = client.get("/api/students", headers=admin_headers).get_json()["data"]
    student_id = listing[0]["id"]
    response = client.delete(f"/api/students/{student_id}", headers=admin_headers)
    assert response.status_code == 200
    assert client.get("/api/students", headers=admin_headers).get_json()["meta"]["total"] == 0


def test_student_cannot_delete_records(client, student_headers, admin_token):
    response = client.delete("/api/students/1", headers=student_headers)
    assert response.status_code == 403


def test_resume_upload_and_download(client, student_headers, resume_file):
    response = client.post(
        "/api/students/me/resume",
        data={"resume": resume_file},
        content_type="multipart/form-data",
        headers=student_headers,
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["has_resume"] is True

    profile = client.get("/api/students/me", headers=student_headers).get_json()["data"]
    download = client.get(
        f"/api/students/{profile['id']}/resume", headers=student_headers
    )
    assert download.status_code == 200
    assert download.data.startswith(b"%PDF")


def test_resume_rejects_unsupported_file_type(client, student_headers):
    response = client.post(
        "/api/students/me/resume",
        data={"resume": (io.BytesIO(b"plain text"), "resume.txt")},
        content_type="multipart/form-data",
        headers=student_headers,
    )
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "invalid_file_type"


def test_resume_upload_requires_student_role(client, company_headers):
    response = client.post(
        "/api/students/me/resume",
        data={"resume": (io.BytesIO(b"%PDF-1.4"), "resume.pdf")},
        content_type="multipart/form-data",
        headers=company_headers,
    )
    assert response.status_code == 403


def test_admin_filters_students_by_search_branch_batch_and_placed(
    client, app, admin_headers, company_headers, job_id
):
    from datetime import date
    from app.extensions import db
    from app.models import Company, PlacementResult, Student

    s1 = client.post(
        "/api/students",
        json={
            "full_name": "Kiran Patel",
            "email": "kiran@example.com",
            "enrollment_no": "CS22B101",
            "department": "Computer Science",
            "cgpa": 8.8,
            "backlogs": 0,
            "graduation_year": 2026,
        },
        headers=admin_headers,
    ).get_json()["data"]
    s2 = client.post(
        "/api/students",
        json={
            "full_name": "Meera Nair",
            "email": "meera@example.com",
            "enrollment_no": "IT22B202",
            "department": "Information Technology",
            "cgpa": 7.6,
            "backlogs": 0,
            "graduation_year": 2027,
        },
        headers=admin_headers,
    ).get_json()["data"]

    with app.app_context():
        company = Company.query.first()
        db.session.add(
            PlacementResult(
                student_id=s1["id"],
                company_id=company.id,
                job_id=job_id,
                role_title="Software Engineer",
                package_lpa=14.0,
                offer_date=date(2026, 11, 10),
                is_published=True,
            )
        )
        db.session.commit()

    # Search by enrollment number and email
    res_q = client.get("/api/students?q=CS22B101", headers=admin_headers)
    assert res_q.status_code == 200
    assert [row["id"] for row in res_q.get_json()["data"]] == [s1["id"]]

    # Filter using branch alias + graduation_year
    res_branch = client.get(
        "/api/students?branch=Information%20Technology&graduation_year=2027",
        headers=admin_headers,
    )
    assert res_branch.status_code == 200
    assert [row["id"] for row in res_branch.get_json()["data"]] == [s2["id"]]

    # Filter by placement status and include job eligibility
    res_placed = client.get(
        f"/api/students?placed=true&job_id={job_id}", headers=admin_headers
    )
    assert res_placed.status_code == 200
    placed_rows = res_placed.get_json()["data"]
    assert [row["id"] for row in placed_rows] == [s1["id"]]
    assert placed_rows[0]["eligibility"]["eligible"] is True

    res_unplaced = client.get("/api/students?placed=false", headers=admin_headers)
    assert res_unplaced.status_code == 200
    assert [row["id"] for row in res_unplaced.get_json()["data"]] == [s2["id"]]

    # Invalid placed value is rejected
    bad_placed = client.get("/api/students?placed=maybe", headers=admin_headers)
    assert bad_placed.status_code == 422


def test_admin_updates_student(client, admin_headers):
    created = client.post(
        "/api/students",
        json={
            "full_name": "Riya Verma",
            "email": "riya@example.com",
            "enrollment_no": "CS22B301",
            "department": "Computer Science",
            "cgpa": 7.5,
            "backlogs": 1,
            "graduation_year": 2026,
            "skills": ["Python"],
        },
        headers=admin_headers,
    ).get_json()["data"]

    res = client.put(
        f"/api/students/{created['id']}",
        json={
            "full_name": "Riya V.",
            "department": "Information Technology",
            "cgpa": 8.4,
            "backlogs": 0,
            "skills": ["Python", "SQL"],
            "phone": "+91 9876500001",
        },
        headers=admin_headers,
    )
    assert res.status_code == 200
    updated = res.get_json()["data"]
    assert updated["name"] == "Riya V."
    assert updated["department"] == "Information Technology"
    assert updated["cgpa"] == 8.4
    assert updated["backlogs"] == 0
    assert updated["skills"] == ["Python", "SQL"]

    bad_res = client.put(
        f"/api/students/{created['id']}",
        json={"department": "Unknown Branch"},
        headers=admin_headers,
    )
    assert bad_res.status_code == 422

    missing_res = client.put(
        "/api/students/99999",
        json={"full_name": "Nobody"},
        headers=admin_headers,
    )
    assert missing_res.status_code == 404


def test_company_cannot_list_or_modify_students(
    client, admin_headers, company_headers
):
    created = client.post(
        "/api/students",
        json={
            "full_name": "Dev Joshi",
            "email": "dev@example.com",
            "enrollment_no": "EC22B401",
            "department": "Electronics & Communication",
            "cgpa": 8.0,
            "graduation_year": 2026,
        },
        headers=admin_headers,
    ).get_json()["data"]

    assert client.get("/api/students", headers=company_headers).status_code == 403
    assert (
        client.put(
            f"/api/students/{created['id']}",
            json={"cgpa": 9.5},
            headers=company_headers,
        ).status_code
        == 403
    )
    assert (
        client.delete(
            f"/api/students/{created['id']}", headers=company_headers
        ).status_code
        == 403
    )
