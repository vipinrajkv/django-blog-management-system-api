"""Pagination that fits into the standard response envelope."""
from rest_framework.pagination import PageNumberPagination

from config.responses import success_response


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50

    def get_paginated_data(self, data):
        return {
            "count": self.page.paginator.count,
            "next": self.get_next_link(),
            "previous": self.get_previous_link(),
            "results": data,
        }


def paginated_success_response(view, queryset, serializer_class, message):
    """Paginate ``queryset`` using a GenericAPIView and wrap it in the envelope."""
    page = view.paginate_queryset(queryset)
    serializer = serializer_class(page, many=True, context=view.get_serializer_context())
    return success_response(message, view.paginator.get_paginated_data(serializer.data))
