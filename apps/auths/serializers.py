from typing import Any

from django.contrib.auth.password_validation import validate_password
from rest_framework.serializers import CharField, EmailField, ModelSerializer, Serializer, ValidationError

from apps.auths.models import User

class UserSerializer(ModelSerializer):
    """A user in the response"""
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")


class UserRegisterSerializer(ModelSerializer):
    """Register: the data of a new user."""
    EMAIL_TAKEN_MESSAGE = "User with this email already exists."
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "password")
        extra_kwargs = {"password": {"write_only": True}}

    def validate_email(self, value: str) -> str:
        email: str = value.lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError(self.EMAIL_TAKEN_MESSAGE)
        return email

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value
    
    def create(self, validated_data: dict[str, Any]) -> User:
        return User.objects.create_user(**validated_data)

class UserLoginSerializer(Serializer):
    """LOGIN: email+pass"""

    INVALID_MESSAGE = "Your email or password is invalid"

    email = EmailField()
    password = CharField(write_only = True)

    def validate(self, attrs: dict[str,Any])-> dict[str,Any]:
        email: str = attrs["email"].lower()
        user: User | None = User.objects.filter(email=email).first()

        if user is None or not user.is_active:
            raise ValidationError(self.INVALID_MESSAGE)
        if not user.check_password(attrs["password"]):
            raise ValidationError(self.INVALID_MESSAGE)

        attrs["user"] = user
        return attrs


class UserUpdateSerializer(ModelSerializer):
    """changable fields of te user (maybe)"""    

    class Meta:
        model = User
        fields = ("first_name", "last_name")