"""Root URL configuration."""

from django.contrib import admin
from django.urls import URLPattern, URLResolver, path, include

urlpatterns: list[URLPattern | URLResolver] = [
    path("admin/", admin.site.urls),
    path("api/auths/", include("apps.auths.urls")),
    path("api/blog/", include("apps.blog.urls")),
]
