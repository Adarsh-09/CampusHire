"""Small, dependency-free request validation helpers."""
import re
from datetime import date, datetime, timezone

from email_validator import EmailNotValidError, validate_email

from .responses import ApiError

PASSWORD_MIN_LENGTH = 8
PHONE_RE = re.compile(r"^[+]?[0-9()\-\s]{7,20}$")


def require(data, *fields):
    """Raise a 422 listing every missing field."""

    missing = [f for f in fields if data.get(f) in (None, "")]
    if missing:
        raise ApiError(
            f"Missing required field(s): {', '.join(missing)}",
            status=422,
            code="validation_error",
            details={f: "This field is required." for f in missing},
        )


def string(data, key, *, required=False, max_length=None, default=None):
    value = data.get(key, default)
    if value is None:
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return None
    if not isinstance(value, str):
        raise ApiError(f"{key} must be a string.", 422, "validation_error")
    value = value.strip()
    if required and not value:
        raise ApiError(f"{key} is required.", 422, "validation_error")
    if max_length and len(value) > max_length:
        raise ApiError(
            f"{key} must be at most {max_length} characters.", 422, "validation_error"
        )
    return value


def number(data, key, *, required=False, default=None, minimum=None, maximum=None):
    value = data.get(key, default)
    if value is None or value == "":
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ApiError(f"{key} must be a number.", 422, "validation_error")
    if minimum is not None and value < minimum:
        raise ApiError(f"{key} must be at least {minimum}.", 422, "validation_error")
    if maximum is not None and value > maximum:
        raise ApiError(f"{key} must be at most {maximum}.", 422, "validation_error")
    return value


def integer(data, key, *, required=False, default=None, minimum=None, maximum=None):
    value = data.get(key, default)
    if value is None or value == "":
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return None
    try:
        as_float = float(value)
        if as_float != int(as_float):
            raise ValueError
        value = int(as_float)
    except (TypeError, ValueError):
        raise ApiError(f"{key} must be an integer.", 422, "validation_error")
    if minimum is not None and value < minimum:
        raise ApiError(f"{key} must be at least {minimum}.", 422, "validation_error")
    if maximum is not None and value > maximum:
        raise ApiError(f"{key} must be at most {maximum}.", 422, "validation_error")
    return value


def boolean(data, key, default=False):
    value = data.get(key, default)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ("true", "1", "yes", "on")
    return bool(value)


def email(data, key="email", *, required=True):
    value = string(data, key, required=required, max_length=190)
    if not value:
        return None
    try:
        result = validate_email(value, check_deliverability=False)
        return result.normalized.lower()
    except EmailNotValidError as exc:
        raise ApiError(
            f"{key}: {exc}", 422, "validation_error", {key: "Enter a valid email address."}
        )


def password(data, key="password", *, required=True):
    value = data.get(key)
    if not value:
        if required:
            raise ApiError("Password is required.", 422, "validation_error")
        return None
    if len(value) < PASSWORD_MIN_LENGTH:
        raise ApiError(
            f"Password must be at least {PASSWORD_MIN_LENGTH} characters.", 422, "validation_error"
        )
    if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ApiError(
            "Password must contain at least one letter and one number.",
            422,
            "validation_error",
        )
    return value


def phone(data, key="phone", *, required=False):
    value = string(data, key, required=required, max_length=20)
    if value and not PHONE_RE.match(value):
        raise ApiError(f"{key} is not a valid phone number.", 422, "validation_error")
    return value


def one_of(data, key, choices, *, required=False, default=None):
    value = data.get(key, default)
    if value in (None, ""):
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return default
    if value not in choices:
        raise ApiError(
            f"{key} must be one of: {', '.join(choices)}.", 422, "validation_error"
        )
    return value


def string_list(data, key, *, max_items=50):
    value = data.get(key)
    if value is None:
        return None
    if isinstance(value, str):
        value = [item.strip() for item in value.split(",")]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ApiError(f"{key} must be a list of strings.", 422, "validation_error")
    cleaned = [item.strip() for item in value if item.strip()]
    if len(cleaned) > max_items:
        raise ApiError(f"{key} must contain at most {max_items} items.", 422, "validation_error")
    return cleaned


def parse_datetime(data, key, *, required=False):
    """Accept ISO-8601 strings (with optional ``Z``) or datetime objects."""
    value = data.get(key)
    if value in (None, ""):
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None)
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise ApiError(f"{key} must be a valid ISO-8601 date.", 422, "validation_error")
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def parse_date(data, key, *, required=False):
    value = data.get(key)
    if value in (None, ""):
        if required:
            raise ApiError(f"{key} is required.", 422, "validation_error")
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        raise ApiError(f"{key} must be a valid date (YYYY-MM-DD).", 422, "validation_error")


def pagination(args, default_per_page=50, max_per_page=200):
    try:
        page = max(1, int(args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1
    try:
        per_page = min(max_per_page, max(1, int(args.get("per_page", default_per_page))))
    except (TypeError, ValueError):
        per_page = default_per_page
    return page, per_page
