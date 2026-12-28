from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    name = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    status = models.CharField(max_length=32, default="active")
    auth_identifier = models.CharField(max_length=255, blank=True, db_index=True)
    user_type = models.CharField(max_length=32, default="customer")

    class Meta:
        db_table = "user"

    def save(self, *args, **kwargs):
        if not self.auth_identifier:
            self.auth_identifier = self.email or self.username
        if not self.name and (self.first_name or self.last_name):
            self.name = f"{self.first_name} {self.last_name}".strip()
        super().save(*args, **kwargs)


class Role(models.Model):
    description = models.CharField(max_length=255)

    class Meta:
        db_table = "role"


class Permission(models.Model):
    name = models.CharField(max_length=128, unique=True)

    class Meta:
        db_table = "permission"


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")

    class Meta:
        db_table = "user_role"
        unique_together = ("user", "role")


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="role_permissions"
    )

    class Meta:
        db_table = "role_permission"
        unique_together = ("role", "permission")


class AuthSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="auth_sessions")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    auth_token = models.CharField(max_length=512)

    class Meta:
        db_table = "auth_session"


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="customer_profile")
    full_name = models.CharField(max_length=255)
    default_address = models.ForeignKey(
        "Address",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="default_for_profiles",
    )
    communication_preferences = models.TextField(blank=True, default="{}")

    class Meta:
        db_table = "customer_profile"
