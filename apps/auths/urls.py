from django.urls import URLPattern, URLResolver, include, path
from rest_framework.routers import SimpleRouter

from apps.auths.views import UserViewSet, TokenRefreshHeaderView

router: SimpleRouter = SimpleRouter(trailing_slash=False)
router.register(prefix="users", viewset=UserViewSet,basename="user")

urlpatterns: list[URLPattern | URLResolver] = [
    path("v1/", include(router.urls)),
    path("v1/token/refresh", TokenRefreshHeaderView.as_view(), name="token-refresh"),
]
