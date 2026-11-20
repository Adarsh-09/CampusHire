"""Configurable eligibility rules attached one-to-one to a job."""
from ..extensions import db


class EligibilityCriteria(db.Model):
    __tablename__ = "eligibility_criteria"
    __table_args__ = (
        db.CheckConstraint("min_cgpa >= 0 AND min_cgpa <= 10", name="ck_eligibility_cgpa"),
        db.CheckConstraint("max_backlogs >= 0", name="ck_eligibility_backlogs"),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(
        db.Integer,
        db.ForeignKey("job_opportunities.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    min_cgpa = db.Column(db.Numeric(4, 2), nullable=False, default=0)
    max_backlogs = db.Column(db.Integer, nullable=False, default=0)
    allowed_branches = db.Column(db.JSON, nullable=False, default=list)
    graduation_year = db.Column(db.Integer)
    requires_resume = db.Column(db.Boolean, nullable=False, default=False)
    additional_requirements = db.Column(db.Text)

    job = db.relationship("JobOpportunity", back_populates="eligibility")

    def to_dict(self) -> dict:
        return {
            "min_cgpa": float(self.min_cgpa),
            "max_backlogs": self.max_backlogs,
            "allowed_branches": self.allowed_branches or [],
            "graduation_year": self.graduation_year,
            "requires_resume": self.requires_resume,
            "additional_requirements": self.additional_requirements,
        }
