from django.urls import URLPattern, URLResolver, include, path
from rest_framework.routers import SimpleRouter

from apps.blog.views import CategoryViewSet, TagViewSet, PostViewSet 

router: SimpleRouter = SimpleRouter(trailing_slash=False)
router.register(prefix="categories", viewset=CategoryViewSet, basename="category")
router.register(prefix="tags", viewset=TagViewSet, basename="tag")
router.register(prefix="posts", viewset=PostViewSet, basename="post")

urlpatterns: list[URLPattern | URLResolver] = [
    path("v1/", include(router.urls)),
]
