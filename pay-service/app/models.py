from django.db import models


class Payment(models.Model):
    """Represents a payment for an order."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("RESERVED", "Reserved"),
        ("CONFIRMED", "Confirmed"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
        ("CANCELLED", "Cancelled"),
    ]

    METHOD_CHOICES = [
        ("CARD", "Credit Card"),
        ("COD", "Cash on Delivery"),
        ("BANKING", "Bank Transfer"),
    ]

    order_id = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=50, choices=METHOD_CHOICES, default="CARD")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Payment(order_id={self.order_id}, status={self.status})"
