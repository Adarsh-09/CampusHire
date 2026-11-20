"""Public reference data used by registration forms and filters."""
from flask import Blueprint

from ..constants import (
    APPLICATION_STATUSES,
    DEPARTMENTS,
    GRADUATION_YEARS,
    JOB_STATUSES,
    JOB_TYPES,
    RECRUITMENT_STATUSES,
    WORK_MODES,
)
from ..utils.responses import success

bp = Blueprint("meta", __name__, url_prefix="/api/meta")


@bp.get("")
def get_meta():
    return success(
        {
            "departments": list(DEPARTMENTS),
            "graduation_years": list(GRADUATION_YEARS),
            "application_statuses": list(APPLICATION_STATUSES),
            "job_statuses": list(JOB_STATUSES),
            "job_types": list(JOB_TYPES),
            "work_modes": list(WORK_MODES),
            "recruitment_statuses": list(RECRUITMENT_STATUSES),
        }
    )
