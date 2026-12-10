from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class DeskUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "department", "is_active")
    list_filter = ("role", "department")
    fieldsets = UserAdmin.fieldsets + (("Service desk", {"fields": ("role", "department")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Service desk", {"fields": ("role", "department")}),)
