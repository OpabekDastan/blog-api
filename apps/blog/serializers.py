from typing import Any

from rest_framework.serializers import IntegerField, ModelSerializer

from apps.auths.models import User
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.utils import make_unique_post_slug

class AuthorSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")

class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")

class TagSerializer(ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")

class PostListSerializer(ModelSerializer):
    """A post in the list."""

    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        )


class PostDetailSerializer(PostListSerializer):
    """One post: the list fields + body and updated_at."""

    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ("body", "updated_at")   

class PostWriteSerializer(ModelSerializer): 
    """CREATE OR CHANGE THE POST"""
    class Meta: 
        model = Post
        fields = ("title", "body", "category", "tags", "status")

    def create(self, validated_data: dict[str, Any])->Post:
        validated_data["slug"] = make_unique_post_slug(validated_data["title"])
        return super().create(validated_data)

class CommentSerializer(ModelSerializer):
    author = AuthorSerializer(read_only = True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body","created_at")