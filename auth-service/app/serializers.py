from __future__ import annotations

from rest_framework import serializers

from app.models import Account


def _permissions_for_role(role: str) -> list[str]:
    """Return the permission list exposed to clients for a role."""
    if role == Account.ROLE_CUSTOMER:
        return [
            "browse_books",
            "manage_cart",
            "checkout",
            "view_orders",
            "review_books",
        ]
    if role == Account.ROLE_STAFF:
        return [
            "manage_books",
            "manage_categories",
            "manage_orders",
            "manage_shipments",
            "view_customers",
        ]
    if role == Account.ROLE_MANAGER:
        return [
            "manage_books",
            "manage_categories",
            "manage_orders",
            "manage_shipments",
            "view_customers",
            "manage_staff",
            "view_reports",
            "confirm_payments",
        ]
    if role == Account.ROLE_SYSTEM:
        return [
            "reserve_stock",
            "reserve_payment",
            "reserve_shipment",
            "verify_review_eligibility",
        ]
    return []


class AccountSerializer(serializers.ModelSerializer):
    """Serialize account details without exposing password hashes."""

    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = [
            "id",
            "name",
            "email",
            "actor_type",
            "role",
            "profile_id",
            "permissions",
            "created_at",
        ]

    def get_permissions(self, obj: Account) -> list[str]:
        """Return derived permissions for the current account."""
        return _permissions_for_role(obj.role)
