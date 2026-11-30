"""Views for apps.blog. Intentionally empty for now."""
"""API views for the blog."""

# Python modules
from typing import Any

# Django modules
from rest_framework.decorators import action
from django.db.models import Count, QuerySet, Q
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.viewsets import ViewSet

# Project modules
from apps.abstracts.decorators import find_queryset_object_by_query_pk, validate_serializer_data
from apps.abstracts.mixins import DRFResponseMixin, CachedListMixin
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.paginators import PostPagination
from apps.blog.permission import IsAuthorOrStaffDelete
from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
      PostDetailSerializer,
        PostListSerializer,
          PostWriteSerializer,
            TagSerializer)
from rest_framework.status import HTTP_204_NO_CONTENT, HTTP_201_CREATED

from apps.blog.tasks import send_new_comment_email

LIST_CACHE_TIMEOUT = 60 * 10
CATEGORIES_CACHE_KEY = "categories"
TAGS_CACHE_KEY = "tags"

class CategoryViewSet(CachedListMixin, ViewSet):
    """All categories, A → Z."""

    permission_classes = (AllowAny,)

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_cached_list_response(
            cache_key=CATEGORIES_CACHE_KEY,
            queryset=Category.objects.order_by("name"),
            serializer_class=CategorySerializer,
            timeout=LIST_CACHE_TIMEOUT,
        )


class TagViewSet(CachedListMixin, ViewSet):
    """All tags, A → Z."""

    permission_classes = (AllowAny,)

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_cached_list_response(
            cache_key=TAGS_CACHE_KEY,
            queryset=Tag.objects.order_by("name"),
            serializer_class=TagSerializer,
            timeout=LIST_CACHE_TIMEOUT,
        )



class PostViewSet(DRFResponseMixin, ViewSet):
    """Posts and their comments."""

    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrStaffDelete)

    def get_posts(self) -> QuerySet[Post]:
        """All posts with the author, the category, the tags and comments_count."""
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
        )

    def get_queryset(self, request: DRFRequest) -> QuerySet[Post]:
        """Published posts + the drafts of the current user."""
        visible: Q = Q(status = Post.Status.PUBLISHED)
        if request.user.is_authenticated:
            visible |= Q(author = request.user)
        return self.get_posts().filter(visible)

    def get_published_posts(self, request: DRFRequest) -> QuerySet[Post]:
        return self.get_posts().filter(status=Post.Status.PUBLISHED)

    def list(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        posts: QuerySet[Post] = self.get_published_posts(request).order_by("-created_at")
        category_slug: str | None = request.query_params.get("category")
        if category_slug:
            posts = posts.filter(category__slug=category_slug)
        return self.get_drf_response(
            request=request,
            data=posts,
            serializer_class=PostListSerializer,
            many=True,
            paginator=PostPagination(),
        )

    @find_queryset_object_by_query_pk(entity_name="Post")
    def retrieve(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        return self.get_drf_response(
            request=request,
            data=kwargs["object"],
            serializer_class=PostDetailSerializer,
        )    

    @validate_serializer_data(serializer_class=PostWriteSerializer)
    def create(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        serializer: PostWriteSerializer = kwargs["serializer"]
        post: Post = serializer.save(author=request.user)
        return self.get_drf_response(
            request=request,
            data=self.get_posts().get(pk=post.pk),
            serializer_class=PostDetailSerializer,
            status_code=HTTP_201_CREATED,
        )

    @find_queryset_object_by_query_pk(entity_name="Post")
    @validate_serializer_data(serializer_class=PostWriteSerializer, with_instance=True)
    def partial_update(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        post: Post = kwargs["object"]
        self.check_object_permissions(request,post)
        serializer: PostWriteSerializer = kwargs["serializer"]
        serializer.save()
        return self.get_drf_response(
            request=request,
            data=self.get_posts().get(pk=post.pk),
            serializer_class=PostDetailSerializer,
        )

    @find_queryset_object_by_query_pk(entity_name="Post")
    def destroy(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        post: Post = kwargs["object"]
        self/self.check_object_permissions(request,post)
        post.delete()
        return DRFResponse(status=HTTP_204_NO_CONTENT) 




    @action(
        methods=("GET", "POST"),
        detail=True,
        url_path="comments",
        url_name="comments",
        permission_classes=(IsAuthenticatedOrReadOnly,),
    )
    @find_queryset_object_by_query_pk(
        entity_name="Post", queryset_method="get_published_posts"
    )
    @validate_serializer_data(serializer_class=CommentSerializer)
    def comments(self, request: DRFRequest, *args: Any, **kwargs: Any) -> DRFResponse:
        post: Post = kwargs["object"]

        if request.method == "GET":
            comments: QuerySet[Comment] = post.comments.select_related(
                "author"
            ).order_by("created_at")
            return self.get_drf_response(
                request=request,
                data=comments,
                serializer_class=CommentSerializer,
                many=True,
            )

        serializer: CommentSerializer = kwargs["serializer"]
        comment: Comment = serializer.save(post=post, author=request.user)
        if post.author_id != request.user.id:
            send_new_comment_email.delay(comment.id)
        return self.get_drf_response(
            request=request,
            data=comment,
            serializer_class=CommentSerializer,
            status_code=HTTP_201_CREATED,
        )
    


    