from rest_framework import serializers
from .models import Organization, User, Task
from django.contrib.auth.password_validation import validate_password

class OrganizationSignupSerializer(serializers.Serializer):
    org_name = serializers.CharField()
    phone = serializers.CharField()
    address = serializers.CharField()
    admin_name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)

    def create(self, validated_data):
        org = Organization.objects.create(
            name=validated_data["org_name"],
            phone=validated_data["phone"],
            address=validated_data["address"],
        )
        user = User.objects.create_user(
            username=validated_data["admin_name"],
            email=validated_data["email"],
            password=validated_data["password"],
            organization=org,
            is_admin=True,
        )
        return user

    def to_representation(self, instance):
        """Return a custom response instead of trying to access org_name on User"""
        return {
            "id": instance.id,
            "username": instance.username,
            "email": instance.email,
            "organization": {
                "id": instance.organization.id,
                "name": instance.organization.name,
                "phone": instance.organization.phone,
                "address": instance.organization.address,
            },
        }

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "is_admin"]


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        validated_data["organization"] = self.context["request"].user.organization
        user = User.objects.create_user(**validated_data)
        return user


class TaskSerializer(serializers.ModelSerializer):
    assigned_users = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True
    )

    class Meta:
        model = Task
        fields = ["id", "title", "description", "deadline", "status", "assigned_users"]

    def create(self, validated_data):
        users = validated_data.pop("assigned_users")
        org = self.context["request"].user.organization
        task = Task.objects.create(organization=org, **validated_data)
        task.assigned_users.set(users)

        from django.core.mail import send_mail
        for user in users:
            send_mail(
                "New Task Assigned",
                f"You have been assigned to task: {task.title}",
                "noreply@etaskify.com",
                [user.email],
            )
        return task
