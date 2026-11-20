"""Secure resume upload handling."""
import os
import uuid
from pathlib import Path

from flask import current_app
from werkzeug.utils import secure_filename

from .responses import ApiError


def save_resume(file_storage):
    """Validate and persist an uploaded resume.

    Returns ``(stored_filename, absolute_path)``. The original filename is
    preserved separately on the Student row for display.
    """
    if file_storage is None or not file_storage.filename:
        raise ApiError("No file was uploaded.", 422, "validation_error")

    original = secure_filename(file_storage.filename)
    extension = original.rsplit(".", 1)[-1].lower() if "." in original else ""
    if extension not in current_app.config["ALLOWED_RESUME_EXTENSIONS"]:
        allowed = ", ".join(sorted(current_app.config["ALLOWED_RESUME_EXTENSIONS"]))
        raise ApiError(f"Resume must be one of: {allowed}.", 422, "invalid_file_type")

    folder = Path(current_app.config["UPLOAD_FOLDER"])
    folder.mkdir(parents=True, exist_ok=True)
    stored = f"{uuid.uuid4().hex}.{extension}"
    destination = folder / stored
    file_storage.save(destination)
    return original, stored, str(destination)


def delete_resume(path):
    if not path:
        return
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:  # pragma: no cover - best effort cleanup
        pass
