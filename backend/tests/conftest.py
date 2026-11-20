"""Shared pytest fixtures."""
import io

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from helpers import auth, create_job, create_user, login


@pytest.fixture()
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def admin_token(app, client):
    create_user(app, role="admin", email="admin@example.com")
    return login(client, "admin@example.com")


@pytest.fixture()
def admin_headers(admin_token):
    return auth(admin_token)


@pytest.fixture()
def student_token(app, client):
    create_user(app, role="student", email="student@example.com", full_name="Asha Student")
    return login(client, "student@example.com")


@pytest.fixture()
def student_headers(student_token):
    return auth(student_token)


@pytest.fixture()
def other_student_token(app, client):
    create_user(app, role="student", email="other@example.com", full_name="Other Student")
    return login(client, "other@example.com")


@pytest.fixture()
def company_token(app, client):
    create_user(app, role="company", email="hr@acme.com", full_name="Acme Corp")
    return login(client, "hr@acme.com")


@pytest.fixture()
def company_headers(company_token):
    return auth(company_token)


@pytest.fixture()
def other_company_token(app, client):
    create_user(app, role="company", email="hr@other.com", full_name="Other Corp")
    return login(client, "hr@other.com")


@pytest.fixture()
def job_id(app, company_token):
    return create_job(app)


@pytest.fixture()
def resume_file():
    return (io.BytesIO(b"%PDF-1.4 demo resume content"), "resume.pdf")
