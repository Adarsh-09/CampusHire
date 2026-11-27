"""Student academic profile."""
from ..extensions import db
from ..utils.time import isoformat, utcnow


class Student(db.Model):
    __tablename__ = "students"
    __table_args__ = (
        db.CheckConstraint("cgpa >= 0 AND cgpa <= 10", name="ck_students_cgpa"),
        db.CheckConstraint("backlogs >= 0", name="ck_students_backlogs"),
        db.Index("ix_students_department_grad", "department", "graduation_year"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    enrollment_no = db.Column(db.String(30), nullable=False, unique=True, index=True)
    department = db.Column(db.String(80), nullable=False)
    cgpa = db.Column(db.Numeric(4, 2), nullable=False, default=0)
    backlogs = db.Column(db.Integer, nullable=False, default=0)
    graduation_year = db.Column(db.Integer, nullable=False)
    skills = db.Column(db.JSON, nullable=False, default=list)
    bio = db.Column(db.String(500))
    linkedin_url = db.Column(db.String(255))
    resume_filename = db.Column(db.String(255))
    resume_path = db.Column(db.String(500))
    resume_uploaded_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="student")
    applications = db.relationship(
        "Application", back_populates="student", cascade="all, delete-orphan", lazy="dynamic"
    )
    placements = db.relationship(
        "PlacementResult", back_populates="student", cascade="all, delete-orphan", lazy="dynamic"
    )

    # -- helpers ----------------------------------------------------------
    @property
    def placement(self):
        """Most recent published placement offer for this student, if any."""
        return (
            self.placements.filter_by(is_published=True)
            .order_by(db.desc("offer_date"), db.desc("id"))
            .first()
        )

    @property
    def is_placed(self) -> bool:
        return self.placement is not None

    def to_dict(self, include_user: bool = True, include_stats: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "enrollment_no": self.enrollment_no,
            "name": self.user.full_name if self.user else None,
            "email": self.user.email if self.user else None,
            "phone": self.user.phone if self.user else None,
            "department": self.department,
            "cgpa": float(self.cgpa) if self.cgpa is not None else None,
            "backlogs": self.backlogs,
            "graduation_year": self.graduation_year,
            "skills": self.skills or [],
            "bio": self.bio,
            "linkedin_url": self.linkedin_url,
            "has_resume": bool(self.resume_path),
            "resume_filename": self.resume_filename,
            "resume_uploaded_at": isoformat(self.resume_uploaded_at),
            "is_placed": self.is_placed,
            "placement": self.placement.to_dict() if self.placement else None,
            "created_at": isoformat(self.created_at),
            "updated_at": isoformat(self.updated_at),
        }
        if include_stats:
            data["application_count"] = self.applications.count()
        return data

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Student {self.enrollment_no}>"
