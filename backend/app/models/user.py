"""Authentication identity shared by all three roles."""
from werkzeug.security import check_password_hash, generate_password_hash

from ..constants import ROLES
from ..extensions import db
from ..utils.time import isoformat, utcnow


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        db.CheckConstraint(f"role IN {ROLES}", name="ck_users_role"),
        db.Index("ix_users_role_active", "role", "is_active"),
    )

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(190), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    last_login_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    student = db.relationship(
        "Student", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    company = db.relationship(
        "Company", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    # -- security ---------------------------------------------------------
    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    # -- serialisation ----------------------------------------------------
    def to_dict(self, include_profile: bool = True) -> dict:
        data = {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "full_name": self.full_name,
            "phone": self.phone,
            "is_active": self.is_active,
            "last_login_at": isoformat(self.last_login_at),
            "created_at": isoformat(self.created_at),
        }
        if include_profile:
            if self.role == "student" and self.student:
                data["profile"] = self.student.to_dict()
            elif self.role == "company" and self.company:
                data["profile"] = self.company.to_dict()
        return data

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<User {self.email} ({self.role})>"
