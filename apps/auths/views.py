"""Views for apps.auths. Intentionally empty for now."""
from typing import Any

from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.abstracts.mixins import DRFResponseMixin
from apps.abstracts.decorators import validate_serializer_data
from apps.auths.models import User
from apps.auths.serializers import UserLoginSerializer, UserSerializer, UserRegisterSerializer, UserUpdateSerializer


ACCESS_TOKEN_HEADER ="X-Access-Token"
REFRESH_TOKEN_HEADER ="X-Refresh-Token"


class UserViewSet(DRFResponseMixin, ViewSet):
    """Register and login in the own profile"""

    @action(
        methods=("POST",),
        detail=False,
        url_path="register",
        url_name="register",
        permission_classes=(AllowAny,),
    )
    @validate_serializer_data(serializer_class=UserRegisterSerializer)
    def register(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        serializer: UserRegisterSerializer = kwargs["serializer"]
        user: User = serializer.save()
        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=UserSerializer,
            status_code=HTTP_201_CREATED
        )

    @action(
        methods=("POST",),
        detail=False,
        url_path="login",
        url_name="login",
        permission_classes=(AllowAny,)
    )
    @validate_serializer_data(serializer_class=UserLoginSerializer)
    def login(
        self,
        request: DRFRequest,
        *args: Any,
        **kwargs: Any
    ) -> DRFResponse:
        serializer: UserLoginSerializer = kwargs["serializer"]
        user: User = serializer.validated_data["user"]
        refresh_token: RefreshToken = RefreshToken.for_user(user)
        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=UserSerializer,
            headers={
                ACCESS_TOKEN_HEADER: str(refresh_token.access_token),
                REFRESH_TOKEN_HEADER: str(refresh_token)
            },
        )

    @action(methods = ("GET", "PATCH"), detail=False, url_path="me", url_name="me")
    @validate_serializer_data(serializer_class=UserUpdateSerializer)
    def me(self,request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        user: User = request.user
        if request.method =="PATCH":
            serializer: UserUpdateSerializer = kwargs["serializer"]
            user = serializer.update(user, serializer.validated_data)
        return self.get_drf_response(
            request=request,
            data=user,
            serializer_class=UserSerializer,
        )

class TokenRefreshHeaderView(TokenRefreshView):
    """ref the token in the body -> a new access token in the header"""

    def post(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        response: DRFResponse = super().post(request, *args, **kwargs)
        access_token: str = response.data.pop("access")
        return DRFResponse(
            status=HTTP_200_OK,
            headers={ACCESS_TOKEN_HEADER:access_token},
        )