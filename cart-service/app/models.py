from django.db import models


class Cart(models.Model):
    """Shopping cart for a customer."""

    customer_id = models.IntegerField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Cart(customer_id={self.customer_id})"


class CartItem(models.Model):
    """An item in a shopping cart."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    book_id = models.IntegerField()
    quantity = models.IntegerField(default=1)

    def __str__(self) -> str:
        return f"CartItem(book_id={self.book_id}, qty={self.quantity})"
