"""Recruiting company profile."""
from ..constants import RECRUITMENT_STATUSES
from ..extensions import db
from ..utils.time import isoformat, utcnow


class Company(db.Model):
    __tablename__ = "companies"
    __table_args__ = (
        db.CheckConstraint(
            f"recruitment_status IN {RECRUITMENT_STATUSES}", name="ck_companies_status"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True, unique=True
    )
    name = db.Column(db.String(140), nullable=False, unique=True, index=True)
    industry = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    website = db.Column(db.String(255))
    logo_url = db.Column(db.String(500))
    contact_name = db.Column(db.String(120), nullable=False)
    contact_email = db.Column(db.String(190), nullable=False)
    contact_phone = db.Column(db.String(20))
    location = db.Column(db.String(120))
    recruitment_status = db.Column(
        db.String(30), nullable=False, default="Actively Hiring"
    )
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="company")
    jobs = db.relationship(
        "JobOpportunity", back_populates="company", cascade="all, delete-orphan", lazy="dynamic"
    )
    placements = db.relationship(
        "PlacementResult", back_populates="company", cascade="all, delete-orphan", lazy="dynamic"
    )

    def to_dict(self, include_stats: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "industry": self.industry,
            "description": self.description,
            "website": self.website,
            "logo_url": self.logo_url,
            "contact_name": self.contact_name,
            "contact_email": self.contact_email,
            "contact_phone": self.contact_phone,
            "location": self.location,
            "recruitment_status": self.recruitment_status,
            "created_at": isoformat(self.created_at),
        }
        if include_stats:
            data["job_count"] = self.jobs.count()
            data["open_job_count"] = self.jobs.filter_by(status="Open").count()
            data["placement_count"] = self.placements.filter_by(is_published=True).count()
        return data

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Company {self.name}>"
