from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from marketplace.models import Order, Restaurant, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Marketplace", {"fields": ("name", "phone", "status", "auth_identifier", "user_type")}),
    )
    list_display = ("username", "email", "user_type", "status")


admin.site.register(Restaurant)
admin.site.register(Order)
