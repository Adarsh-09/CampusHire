"""Uniform JSON envelopes used by every endpoint."""
from flask import jsonify


def success(data=None, status=200, meta=None):
    body = {"success": True, "data": data}
    if meta is not None:
        body["meta"] = meta
    return jsonify(body), status


def failure(message, status=400, code="bad_request", details=None):
    body = {"success": False, "error": {"code": code, "message": message}}
    if details is not None:
        body["error"]["details"] = details
    return jsonify(body), status


class ApiError(Exception):
    """Raised by services/routes to produce a clean JSON error response."""

    def __init__(self, message, status=400, code="bad_request", details=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.details = details
