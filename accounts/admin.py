"""Admin pages for FoodBridge users."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class FoodBridgeUserAdmin(UserAdmin):
    """Shows the role and organisation next to the standard user fields."""

    list_display = ("username", "email", "role", "organisation_name")
    list_filter = ("role",)
    fieldsets = UserAdmin.fieldsets + (
        ("FoodBridge", {"fields": ("role", "organisation_name")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("FoodBridge", {"fields": ("role", "organisation_name")}),
    )
