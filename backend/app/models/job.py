"""Job / internship opportunity posted by a company."""
from ..constants import JOB_STATUSES, JOB_TYPES, WORK_MODES
from ..extensions import db
from ..utils.time import isoformat, utcnow


class JobOpportunity(db.Model):
    __tablename__ = "job_opportunities"
    __table_args__ = (
        db.CheckConstraint(f"status IN {JOB_STATUSES}", name="ck_jobs_status"),
        db.CheckConstraint(f"job_type IN {JOB_TYPES}", name="ck_jobs_type"),
        db.CheckConstraint(f"work_mode IN {WORK_MODES}", name="ck_jobs_work_mode"),
        db.CheckConstraint("package_lpa >= 0", name="ck_jobs_package"),
        db.CheckConstraint("openings > 0", name="ck_jobs_openings"),
        db.Index("ix_jobs_company_status", "company_id", "status"),
        db.Index("ix_jobs_deadline", "deadline"),
    )

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(
        db.Integer, db.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    responsibilities = db.Column(db.JSON, nullable=False, default=list)
    job_type = db.Column(db.String(30), nullable=False, default="Full-time")
    work_mode = db.Column(db.String(30), nullable=False, default="On-campus")
    location = db.Column(db.String(120), nullable=False)
    package_lpa = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    openings = db.Column(db.Integer, nullable=False, default=1)
    deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Open")
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    company = db.relationship("Company", back_populates="jobs")
    eligibility = db.relationship(
        "EligibilityCriteria",
        back_populates="job",
        uselist=False,
        cascade="all, delete-orphan",
    )
    applications = db.relationship(
        "Application", back_populates="job", cascade="all, delete-orphan", lazy="dynamic"
    )

    @property
    def is_open(self) -> bool:
        return self.status == "Open" and self.deadline >= utcnow()

    def to_dict(self, include_company: bool = True, include_stats: bool = False) -> dict:
        data = {
            "id": self.id,
            "company_id": self.company_id,
            "title": self.title,
            "description": self.description,
            "responsibilities": self.responsibilities or [],
            "job_type": self.job_type,
            "work_mode": self.work_mode,
            "location": self.location,
            "package_lpa": float(self.package_lpa),
            "openings": self.openings,
            "deadline": isoformat(self.deadline),
            "status": self.status,
            "is_open": self.is_open,
            "created_at": isoformat(self.created_at),
            "eligibility": self.eligibility.to_dict() if self.eligibility else None,
        }
        if include_company:
            data["company"] = self.company.to_dict() if self.company else None
        if include_stats:
            data["application_count"] = self.applications.count()
        return data

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Job {self.title} @ {self.company_id}>"
