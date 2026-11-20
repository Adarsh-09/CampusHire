"""Blueprint registration."""
from .analytics import bp as analytics_bp
from .applications import bp as applications_bp
from .auth import bp as auth_bp
from .companies import bp as companies_bp
from .eligibility import bp as eligibility_bp
from .jobs import bp as jobs_bp
from .meta import bp as meta_bp
from .placements import bp as placements_bp
from .public import bp as public_bp
from .students import bp as students_bp

BLUEPRINTS = (
    auth_bp,
    students_bp,
    companies_bp,
    jobs_bp,
    eligibility_bp,
    applications_bp,
    placements_bp,
    analytics_bp,
    meta_bp,
    public_bp,
)


def register_blueprints(app):
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
