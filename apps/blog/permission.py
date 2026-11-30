from typing import Any

from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse

from apps.blog.models import Post


class IsAuthorOrStaffDelete(BasePermission):
    message = "you are not author of this post access denied"

    def has_object_permission(self, request: DRFRequest, view: Any, obj: Post) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE" and request.user.is_staff:
            return True
        return obj.author_id == request._user.id