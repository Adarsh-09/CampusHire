"""Authentication and account endpoints."""
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required

from ..constants import DEPARTMENTS, GRADUATION_YEARS, ROLE_COMPANY, ROLE_STUDENT
from ..extensions import db
from ..models import Company, Student, User
from ..utils.auth import current_user
from ..utils.responses import ApiError, success
from ..utils.time import utcnow
from ..utils.validators import (
    email as validate_email,
    integer,
    number,
    password as validate_password,
    phone as validate_phone,
    string,
    string_list,
)

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _issue_token(user: User):
    token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return {"access_token": token, "token_type": "Bearer", "user": user.to_dict()}


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    role = string(data, "role", required=True)
    if role not in (ROLE_STUDENT, ROLE_COMPANY):
        raise ApiError(
            "Registration is available for students and companies only.",
            422,
            "validation_error",
        )

    account_email = validate_email(data, "email")
    raw_password = validate_password(data, "password")
    full_name = string(data, "full_name", required=True, max_length=120)

    if User.query.filter(db.func.lower(User.email) == account_email).first():
        raise ApiError("An account with this email already exists.", 409, "email_taken")

    if role == ROLE_STUDENT:
        enrollment_no = string(data, "enrollment_no", required=True, max_length=30)
        if Student.query.filter_by(enrollment_no=enrollment_no).first():
            raise ApiError("This enrollment number is already registered.", 409, "enrollment_taken")
        department = string(data, "department", required=True, max_length=80)
        if department not in DEPARTMENTS:
            raise ApiError("Select a valid department.", 422, "validation_error")
        cgpa = number(data, "cgpa", required=True, minimum=0, maximum=10)
        backlogs = integer(data, "backlogs", default=0, minimum=0, maximum=50)
        graduation_year = integer(
            data, "graduation_year", required=True, minimum=2020, maximum=2035
        )
        if graduation_year not in GRADUATION_YEARS:
            raise ApiError(
                f"Graduation year must be one of {', '.join(map(str, GRADUATION_YEARS))}.",
                422,
                "validation_error",
            )
    else:
        company_name = string(data, "company_name", required=True, max_length=140)
        industry = string(data, "industry", required=True, max_length=100)
        if Company.query.filter(db.func.lower(Company.name) == company_name.lower()).first():
            raise ApiError("A company with this name already exists.", 409, "company_taken")

    user = User(
        email=account_email,
        role=role,
        full_name=full_name,
        phone=validate_phone(data, required=False),
        is_active=True,
    )
    user.set_password(raw_password)
    db.session.add(user)
    db.session.flush()

    if role == ROLE_STUDENT:
        profile = Student(
            user_id=user.id,
            enrollment_no=enrollment_no,
            department=department,
            cgpa=cgpa,
            backlogs=backlogs,
            graduation_year=graduation_year,
            skills=string_list(data, "skills") or [],
        )
        db.session.add(profile)
    else:
        profile = Company(
            user_id=user.id,
            name=company_name,
            industry=industry,
            description=string(data, "description", max_length=2000),
            website=string(data, "website", max_length=255),
            location=string(data, "location", max_length=120),
            contact_name=full_name,
            contact_email=account_email,
            contact_phone=user.phone,
            recruitment_status="Actively Hiring",
        )
        db.session.add(profile)

    db.session.commit()
    return success(_issue_token(user), status=201)


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    account_email = validate_email(data, "email")
    raw_password = data.get("password") or ""
    if not raw_password:
        raise ApiError("Password is required.", 422, "validation_error")

    user = User.query.filter(db.func.lower(User.email) == account_email).first()
    if user is None or not user.check_password(raw_password):
        # Same message for unknown account and wrong password (no enumeration).
        raise ApiError("Invalid email or password.", 401, "invalid_credentials")
    if not user.is_active:
        raise ApiError("This account has been deactivated.", 403, "account_inactive")

    user.last_login_at = utcnow()
    db.session.commit()
    return success(_issue_token(user))


@bp.get("/me")
@jwt_required()
def me():
    return success(current_user().to_dict())


@bp.put("/me")
@jwt_required()
def update_me():
    user = current_user()
    data = request.get_json(silent=True) or {}
    if "full_name" in data:
        user.full_name = string(data, "full_name", required=True, max_length=120)
    if "phone" in data:
        user.phone = validate_phone(data, required=False)
    db.session.commit()
    return success(user.to_dict())


@bp.post("/change-password")
@jwt_required()
def change_password():
    user = current_user()
    data = request.get_json(silent=True) or {}
    current = data.get("current_password") or ""
    if not user.check_password(current):
        raise ApiError("Current password is incorrect.", 400, "invalid_password")
    new_password = validate_password(data, "new_password")
    user.set_password(new_password)
    db.session.commit()
    return success({"message": "Password updated successfully."})


@bp.post("/logout")
@jwt_required()
def logout():
    # JWTs are stateless; the client discards the token. Kept as an explicit
    # endpoint so clients share one logout flow across future token strategies.
    return success({"message": "Signed out successfully."})
