"""Central DRF exception handler that keeps every error in the standard envelope."""
import logging

from django.config.exceptions import ObjectDoesNotExist
from django.config.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.views import set_rollback

from config.responses import error_response

logger = logging.getLogger(__name__)

PRESERVED_HEADERS = ("WWW-Authenticate", "Retry-After")


def _as_error_dict(data):
    """Validation errors can be a dict or a list; always return a dict."""
    if isinstance(data, dict):
        return data
    return {"non_field_errors": data if isinstance(data, list) else [data]}


def custom_exception_handler(exc, context):
    """Convert any exception into ``{"success": false, "message", "errors"}``."""
    if isinstance(exc, DjangoValidationError):
        exc = exceptions.ValidationError(
            detail=exc.message_dict if hasattr(exc, "error_dict") else exc.messages
        )
    elif isinstance(exc, (Http404, ObjectDoesNotExist)):
        exc = exceptions.NotFound("The requested resource was not found.")
    elif isinstance(exc, IntegrityError):
        logger.warning("IntegrityError: %s", exc)
        set_rollback()
        return error_response(
            "The request conflicts with existing data.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    response = drf_exception_handler(exc, context)

    if response is None:
        logger.exception("Unhandled exception", exc_info=exc)
        return error_response(
            "An unexpected error occurred. Please try again later.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, exceptions.ValidationError):
        envelope = error_response(
            "Validation failed.", _as_error_dict(response.data), response.status_code
        )
    else:
        detail = response.data.get("detail") if isinstance(response.data, dict) else None
        envelope = error_response(
            str(detail) if detail else "Request could not be completed.",
            status_code=response.status_code,
        )

    for header in PRESERVED_HEADERS:
        if response.has_header(header):
            envelope[header] = response[header]
    return envelope
