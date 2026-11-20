"""Authentication, registration and account security tests."""
from helpers import auth, create_user


STUDENT_PAYLOAD = {
    "role": "student",
    "full_name": "Nina Patel",
    "email": "nina@example.com",
    "password": "Secure123",
    "enrollment_no": "CS22B099",
    "department": "Computer Science",
    "cgpa": 8.4,
    "backlogs": 0,
    "graduation_year": 2026,
}


def test_student_registration_returns_token_and_profile(client):
    response = client.post("/api/auth/register", json=STUDENT_PAYLOAD)
    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["access_token"]
    assert data["user"]["role"] == "student"
    assert data["user"]["profile"]["enrollment_no"] == "CS22B099"
    assert data["user"]["profile"]["cgpa"] == 8.4


def test_registration_hashes_password(client):
    client.post("/api/auth/register", json=STUDENT_PAYLOAD)
    response = client.post(
        "/api/auth/login", json={"email": "nina@example.com", "password": "Secure123"}
    )
    assert response.status_code == 200
    # The plain-text password must never be stored or returned.
    assert "password" not in response.get_json()["data"]["user"]
    assert "password_hash" not in response.get_json()["data"]["user"]


def test_duplicate_email_rejected(client):
    client.post("/api/auth/register", json=STUDENT_PAYLOAD)
    response = client.post("/api/auth/register", json=STUDENT_PAYLOAD)
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "email_taken"


def test_duplicate_enrollment_rejected(client):
    client.post("/api/auth/register", json=STUDENT_PAYLOAD)
    payload = {**STUDENT_PAYLOAD, "email": "different@example.com"}
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "enrollment_taken"


def test_weak_password_rejected(client):
    response = client.post(
        "/api/auth/register", json={**STUDENT_PAYLOAD, "password": "short"}
    )
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "validation_error"


def test_invalid_email_rejected(client):
    response = client.post(
        "/api/auth/register", json={**STUDENT_PAYLOAD, "email": "not-an-email"}
    )
    assert response.status_code == 422


def test_cgpa_out_of_range_rejected(client):
    response = client.post("/api/auth/register", json={**STUDENT_PAYLOAD, "cgpa": 11})
    assert response.status_code == 422


def test_login_wrong_password(client, student_token):
    response = client.post(
        "/api/auth/login", json={"email": "student@example.com", "password": "Wrong123"}
    )
    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "invalid_credentials"


def test_login_unknown_email_same_error(client):
    response = client.post(
        "/api/auth/login", json={"email": "ghost@example.com", "password": "Whatever1"}
    )
    assert response.status_code == 401
    assert response.get_json()["error"]["message"] == "Invalid email or password."


def test_inactive_account_cannot_login(app, client):
    create_user(app, role="student", email="inactive@example.com", is_active=False)
    response = client.post(
        "/api/auth/login",
        json={"email": "inactive@example.com", "password": "Passw0rd1"},
    )
    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "account_inactive"


def test_me_requires_authentication(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_returns_current_user(client, student_headers):
    response = client.get("/api/auth/me", headers=student_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["email"] == "student@example.com"


def test_change_password_flow(client, student_headers):
    response = client.post(
        "/api/auth/change-password",
        json={"current_password": "Passw0rd1", "new_password": "NewPass123"},
        headers=student_headers,
    )
    assert response.status_code == 200
    old = client.post(
        "/api/auth/login",
        json={"email": "student@example.com", "password": "Passw0rd1"},
    )
    assert old.status_code == 401
    new = client.post(
        "/api/auth/login",
        json={"email": "student@example.com", "password": "NewPass123"},
    )
    assert new.status_code == 200


def test_change_password_wrong_current(client, student_headers):
    response = client.post(
        "/api/auth/change-password",
        json={"current_password": "nope", "new_password": "NewPass123"},
        headers=student_headers,
    )
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "invalid_password"


def test_company_registration_creates_company_profile(client):
    response = client.post(
        "/api/auth/register",
        json={
            "role": "company",
            "full_name": "Vikram Shah",
            "email": "vikram@zenith.com",
            "password": "Secure123",
            "company_name": "Zenith Labs",
            "industry": "Software",
            "location": "Pune",
        },
    )
    assert response.status_code == 201
    user = response.get_json()["data"]["user"]
    assert user["profile"]["name"] == "Zenith Labs"
    assert user["profile"]["contact_name"] == "Vikram Shah"


def test_company_name_must_be_unique(client):
    payload = {
        "role": "company",
        "full_name": "Vikram Shah",
        "email": "vikram@zenith.com",
        "password": "Secure123",
        "company_name": "Zenith Labs",
        "industry": "Software",
    }
    client.post("/api/auth/register", json=payload)
    response = client.post(
        "/api/auth/register", json={**payload, "email": "other@zenith.com"}
    )
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "company_taken"


def test_logout_endpoint(client, student_token):
    response = client.post("/api/auth/logout", headers=auth(student_token))
    assert response.status_code == 200
