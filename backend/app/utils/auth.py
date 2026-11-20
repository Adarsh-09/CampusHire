"""Role-based authorisation helpers."""
from functools import wraps

from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from ..extensions import db
from ..models import User
from .responses import ApiError


def current_user() -> User:
    """Resolve the JWT subject to a live User row.

    Raises 401 when the token is valid but the account no longer exists, which
    prevents dangling identities from accessing protected endpoints.
    """
    identity = get_jwt_identity()
    if identity is None:
        raise ApiError("Authentication required.", 401, "unauthorized")
    user = db.session.get(User, int(identity))
    if user is None:
        raise ApiError("Account no longer exists.", 401, "unauthorized")
    if not user.is_active:
        raise ApiError("This account has been deactivated.", 403, "account_inactive")
    return user


def role_required(*roles):
    """Decorator enforcing JWT authentication and one of the allowed roles."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = current_user()
            if roles and user.role not in roles:
                raise ApiError(
                    "You do not have permission to perform this action.",
                    403,
                    "forbidden",
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def ensure_owner(user: User, owner_user_id, resource: str = "resource"):
    """Allow admins or the owner of a company-scoped resource."""
    if user.role == "admin":
        return
    if owner_user_id != user.id:
        raise ApiError(f"You cannot manage this {resource}.", 403, "forbidden")
