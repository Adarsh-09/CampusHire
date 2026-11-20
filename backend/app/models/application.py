"""A student's application to a job opportunity."""
from ..constants import APPLICATION_STATUSES
from ..extensions import db
from ..utils.time import isoformat, utcnow


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (
        db.UniqueConstraint("job_id", "student_id", name="uq_applications_job_student"),
        db.CheckConstraint(f"status IN {APPLICATION_STATUSES}", name="ck_applications_status"),
        db.Index("ix_applications_status_applied", "status", "applied_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(
        db.Integer, db.ForeignKey("job_opportunities.id", ondelete="CASCADE"), nullable=False
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    status = db.Column(db.String(30), nullable=False, default="Applied")
    cover_note = db.Column(db.String(1000))
    recruiter_note = db.Column(db.String(1000))
    applied_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    status_updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    job = db.relationship("JobOpportunity", back_populates="applications")
    student = db.relationship("Student", back_populates="applications")

    def to_dict(self, include_job: bool = True, include_student: bool = True) -> dict:
        data = {
            "id": self.id,
            "job_id": self.job_id,
            "student_id": self.student_id,
            "status": self.status,
            "cover_note": self.cover_note,
            "recruiter_note": self.recruiter_note,
            "applied_at": isoformat(self.applied_at),
            "status_updated_at": isoformat(self.status_updated_at),
        }
        if include_job and self.job:
            data["job"] = {
                "id": self.job.id,
                "title": self.job.title,
                "package_lpa": float(self.job.package_lpa),
                "location": self.job.location,
                "job_type": self.job.job_type,
                "deadline": isoformat(self.job.deadline),
            }
            if self.job.company:
                data["company"] = {
                    "id": self.job.company.id,
                    "name": self.job.company.name,
                    "industry": self.job.company.industry,
                }
        if include_student and self.student:
            data["student"] = {
                "id": self.student.id,
                "name": self.student.user.full_name if self.student.user else None,
                "email": self.student.user.email if self.student.user else None,
                "enrollment_no": self.student.enrollment_no,
                "department": self.student.department,
                "cgpa": float(self.student.cgpa),
                "backlogs": self.student.backlogs,
                "graduation_year": self.student.graduation_year,
                "has_resume": bool(self.student.resume_path),
            }
        return data

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Application {self.id} status={self.status}>"
