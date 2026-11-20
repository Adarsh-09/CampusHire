"""Recruiting company management."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import or_

from ..constants import RECRUITMENT_STATUSES
from ..extensions import db
from ..models import Company, User
from ..utils.auth import current_user, role_required
from ..utils.responses import ApiError, success
from ..utils.validators import (
    email as validate_email,
    one_of,
    pagination,
    password as validate_password,
    phone as validate_phone,
    string,
)

bp = Blueprint("companies", __name__, url_prefix="/api/companies")


def _company_or_404(company_id: int) -> Company:
    company = db.session.get(Company, company_id)
    if company is None:
        raise ApiError("Company not found.", 404, "not_found")
    return company


def _apply_company_fields(company: Company, data: dict, *, creating=False):
    if creating or "name" in data:
        name = string(data, "name", required=creating, max_length=140)
        if name:
            clash = Company.query.filter(
                db.func.lower(Company.name) == name.lower(),
                Company.id != (company.id or 0),
            ).first()
            if clash:
                raise ApiError("A company with this name already exists.", 409, "company_taken")
            company.name = name
    if creating or "industry" in data:
        company.industry = string(data, "industry", required=creating, max_length=100)
    if creating or "contact_name" in data:
        company.contact_name = string(
            data, "contact_name", required=creating, max_length=120
        )
    if creating or "contact_email" in data:
        company.contact_email = validate_email(data, "contact_email")
    if "contact_phone" in data:
        company.contact_phone = validate_phone(data, "contact_phone")
    for field, limit in (
        ("description", 4000),
        ("website", 255),
        ("location", 120),
        ("logo_url", 500),
    ):
        if field in data:
            setattr(company, field, string(data, field, max_length=limit))
    if "recruitment_status" in data:
        company.recruitment_status = one_of(
            data, "recruitment_status", RECRUITMENT_STATUSES, default="Actively Hiring"
        )


@bp.get("")
@jwt_required()
def list_companies():
    page, per_page = pagination(request.args)
    query = Company.query
    search = request.args.get("q", "").strip()
    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(Company.name.ilike(like), Company.industry.ilike(like))
        )
    if request.args.get("industry"):
        query = query.filter(Company.industry == request.args["industry"])
    if request.args.get("status"):
        query = query.filter(Company.recruitment_status == request.args["status"])

    total = query.count()
    companies = (
        query.order_by(Company.name)
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    user = current_user()
    include_stats = user.role == "admin"
    return success(
        [company.to_dict(include_stats=include_stats) for company in companies],
        meta={
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": (total + per_page - 1) // per_page,
        },
    )


@bp.get("/me")
@role_required("company")
def get_my_company():
    company = current_user().company
    if company is None:
        raise ApiError("Company profile is missing.", 404, "not_found")
    return success(company.to_dict(include_stats=True))


@bp.put("/me")
@role_required("company")
def update_my_company():
    company = current_user().company
    if company is None:
        raise ApiError("Company profile is missing.", 404, "not_found")
    data = request.get_json(silent=True) or {}
    _apply_company_fields(company, data)
    if "contact_name" in data:
        company.user.full_name = company.contact_name
    db.session.commit()
    return success(company.to_dict(include_stats=True))


@bp.get("/<int:company_id>")
@jwt_required()
def get_company(company_id):
    company = _company_or_404(company_id)
    return success(company.to_dict(include_stats=True))


@bp.post("")
@role_required("admin")
def create_company():
    data = request.get_json(silent=True) or {}
    company = Company(contact_email=validate_email(data, "contact_email"))
    _apply_company_fields(company, data, creating=True)

    account_email = data.get("account_email")
    raw_password = data.get("password") or "Company@123"
    if account_email:
        account_email = validate_email(data, "account_email")
        if User.query.filter(db.func.lower(User.email) == account_email).first():
            raise ApiError("An account with this email already exists.", 409, "email_taken")
        if data.get("password"):
            validate_password(data, "password")
        user = User(
            email=account_email,
            role="company",
            full_name=company.contact_name,
            phone=company.contact_phone,
        )
        user.set_password(raw_password)
        db.session.add(user)
        db.session.flush()
        company.user_id = user.id

    db.session.add(company)
    db.session.commit()
    return success(company.to_dict(include_stats=True), status=201)


@bp.put("/<int:company_id>")
@role_required("admin", "company")
def update_company(company_id):
    company = _company_or_404(company_id)
    user = current_user()
    if user.role == "company" and company.user_id != user.id:
        raise ApiError("You can only edit your own company.", 403, "forbidden")
    data = request.get_json(silent=True) or {}
    _apply_company_fields(company, data)
    if company.user and "contact_name" in data:
        company.user.full_name = company.contact_name
    db.session.commit()
    return success(company.to_dict(include_stats=True))


@bp.delete("/<int:company_id>")
@role_required("admin")
def delete_company(company_id):
    company = _company_or_404(company_id)
    if company.user:
        db.session.delete(company.user)
    else:
        db.session.delete(company)
    db.session.commit()
    return success({"message": "Company deleted."})
