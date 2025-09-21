from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Organization, Task

# Register Organization
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone", "address")
    search_fields = ("name", "phone")


# Custom UserAdmin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "username", "email", "organization", "is_admin", "is_staff", "is_superuser")
    search_fields = ("email", "username")
    list_filter = ("is_admin", "is_staff", "is_superuser")
    fieldsets = (
        (None, {"fields": ("username", "email", "password")}),
        ("Permissions", {"fields": ("is_admin", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Organization", {"fields": ("organization",)}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2", "organization", "is_admin"),
        }),
    )


# Register Task
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "organization", "status", "deadline")
    search_fields = ("title", "description")
    list_filter = ("status", "organization")

