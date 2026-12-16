"""Helpers that build the standardized API response envelope."""
from rest_framework import status
from rest_framework.response import Response


def success_response(
    message="Action completed successfully",
    data=None,
    status_code=status.HTTP_200_OK,
):
    """Return ``{"success": true, "message": ..., "data": ...}``."""
    return Response(
        {"success": True, "message": message, "data": {} if data is None else data},
        status=status_code,
    )


def error_response(
    message,
    errors=None,
    status_code=status.HTTP_400_BAD_REQUEST,
):
    """Return ``{"success": false, "message": ..., "errors": ...}``."""
    return Response(
        {"success": False, "message": message, "errors": errors or {}},
        status=status_code,
    )
