"""Decorators for ViewSet defs(methods): find an object, validate the data."""

from functools import wraps
from typing import Callable, Any

from django.db.models import Model, QuerySet
from rest_framework.request import Request as DRFRequest
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND
from rest_framework.response import Response as DRFResponse
from django.utils.translation import gettext as _

WRITE_METHODS: tuple[str, ...] = ("POST", "PUT", "PATCH")

def find_queryset_object_by_query_pk(
    entity_name: str,
    queryset_method: str = "get_queryset",
) -> Callable:
    """Find the object by primary key from the domain(URL). Answer 400 or  404 if the none"""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(
            self: Any,
            request: DRFRequest,
            *args: Any,
            **kwargs: Any,
        ) -> DRFResponse:
            pk: str = kwargs.get("pk", "")
            if not pk.isdigit():
                return DRFResponse(
                    data={
                        "detail": f"{entity_name} ID must be a number."},
                    status=HTTP_400_BAD_REQUEST,
                )
            queryset: QuerySet = getattr(self, queryset_method)(request)
            found: Model | None = queryset.filter(pk=pk).first()
            if found is None:
                return DRFResponse(
                    data={"detail": f"{entity_name} with ID {pk} not found."},
                    status=HTTP_404_NOT_FOUND,
                )

            kwargs["object"] = queryset.get(pk=pk)
            return func(self, request, *args, **kwargs)

        return wrapper

    return decorator


def validate_serializer_data(
    serializer_class: type[Serializer],
    with_instance: bool = False,
) -> Callable:
    """Check the request data with the serializer. Answer 400 if is wrong.
    in there only POST PUT PATCH methods are checked others go on as they are
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(
            self,
            request: DRFRequest,
            *args: Any,
            **kwargs: Any,
        ) -> DRFResponse:
            if request.method not in WRITE_METHODS:
                return func(self, request, *args,**kwargs)
            instance: Model | None = kwargs.get ("object") if with_instance else None
            serializer: Serializer = serializer_class(
                instance = instance,
                data=request.data,
                partial=request.method == "PATCH",
                context={"request": request},
            )
            if not serializer.is_valid():
                return DRFResponse(
                    data=serializer.errors,
                    status=HTTP_400_BAD_REQUEST,
                )

            kwargs["serializer"] = serializer
            return func(self, request, *args, **kwargs)

        return wrapper

    return decorator

