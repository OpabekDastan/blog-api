"""Mixins for ViewSets of all apps"""

from typing import Any

from rest_framework.pagination import BasePagination
from rest_framework.request import Request as DRFRequest
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_200_OK
from rest_framework.response import Response as DRFResponse


class DRFResponseMixin:
    """Mixin to get DRF response."""

    def get_drf_response(
        self,
        request: DRFRequest,
        data: Any,
        serializer_class: type[Serializer],
        many: bool = False,
        paginator: BasePagination | None = None,
        status_code: int = HTTP_200_OK,
        headers: dict[str, str] | None = None,
    ) -> DRFResponse:
        
        if paginator is not None:
            data = paginator.paginate_queryset(data, request,  view=self)

        serializer: Serializer = serializer_class(
            data, many=many, context={"request": request}
        )

        if paginator is not None:
            return paginator.get_paginated_response(serializer.data)
        return DRFResponse(data=serializer.data, status=status_code, headers=headers)