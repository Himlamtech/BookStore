from __future__ import annotations

from django.db import models


class Account(models.Model):
    """Represents an authenticated actor account."""

    ACTOR_TYPE_USER = "USER"
    ACTOR_TYPE_ADMIN = "ADMIN"
    ACTOR_TYPE_SYSTEM = "SYSTEM"

    ROLE_CUSTOMER = "CUSTOMER"
    ROLE_STAFF = "STAFF"
    ROLE_MANAGER = "MANAGER"
    ROLE_SYSTEM = "SYSTEM"

    ACTOR_TYPE_CHOICES = [
        (ACTOR_TYPE_USER, "User"),
        (ACTOR_TYPE_ADMIN, "Admin"),
        (ACTOR_TYPE_SYSTEM, "System"),
    ]

    ROLE_CHOICES = [
        (ROLE_CUSTOMER, "Customer"),
        (ROLE_STAFF, "Staff"),
        (ROLE_MANAGER, "Manager"),
        (ROLE_SYSTEM, "System"),
    ]

    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)
    actor_type = models.CharField(max_length=20, choices=ACTOR_TYPE_CHOICES)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    profile_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        """Return the account label."""
        return f"{self.role}:{self.email}"
