from django.db import models


class Shipment(models.Model):
    """Represents a shipment for an order."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PROCESSING", "Processing"),
        ("SHIPPED", "Shipped"),
        ("DELIVERED", "Delivered"),
        ("FAILED", "Failed"),
        ("CANCELLED", "Cancelled"),
    ]

    order_id = models.IntegerField()
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Shipment(order_id={self.order_id}, status={self.status})"
