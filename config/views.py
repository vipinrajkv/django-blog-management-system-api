"""JSON error pages for URLs that never reach DRF (unknown routes, server errors)."""
from django.http import JsonResponse


def not_found(request, exception=None):
    return JsonResponse(
        {"success": False, "message": "The requested resource was not found.", "errors": {}},
        status=404,
    )


def server_error(request):
    return JsonResponse(
        {"success": False, "message": "Internal server error.", "errors": {}},
        status=500,
    )
