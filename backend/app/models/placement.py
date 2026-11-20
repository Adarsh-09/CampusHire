"""Confirmed placement offer (placement result)."""
from ..extensions import db
from ..utils.time import isoformat, utcnow


class PlacementResult(db.Model):
    __tablename__ = "placement_results"
    __table_args__ = (
        db.UniqueConstraint("student_id", "job_id", name="uq_placements_student_job"),
        db.CheckConstraint("package_lpa >= 0", name="ck_placements_package"),
        db.Index("ix_placements_company_year", "company_id", "offer_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    company_id = db.Column(
        db.Integer, db.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    job_id = db.Column(
        db.Integer, db.ForeignKey("job_opportunities.id", ondelete="SET NULL"), nullable=True
    )
    role_title = db.Column(db.String(160), nullable=False)
    package_lpa = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    location = db.Column(db.String(120))
    offer_date = db.Column(db.Date, nullable=False, default=lambda: utcnow().date())
    is_published = db.Column(db.Boolean, nullable=False, default=True)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    student = db.relationship("Student", back_populates="placements")
    company = db.relationship("Company", back_populates="placements")
    job = db.relationship("JobOpportunity")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "company_id": self.company_id,
            "job_id": self.job_id,
            "role_title": self.role_title,
            "package_lpa": float(self.package_lpa),
            "location": self.location,
            "offer_date": self.offer_date.isoformat() if self.offer_date else None,
            "is_published": self.is_published,
            "notes": self.notes,
            "student": {
                "id": self.student.id,
                "name": self.student.user.full_name if self.student.user else None,
                "email": self.student.user.email if self.student.user else None,
                "enrollment_no": self.student.enrollment_no,
                "department": self.student.department,
                "graduation_year": self.student.graduation_year,
            }
            if self.student
            else None,
            "company": {
                "id": self.company.id,
                "name": self.company.name,
                "industry": self.company.industry,
            }
            if self.company
            else None,
            "job": {
                "id": self.job.id,
                "title": self.job.title,
            }
            if self.job
            else None,
            "created_at": isoformat(self.created_at),
        }
