from django.db import models


class Review(models.Model):
    """A customer review/rating for a book."""

    customer_id = models.IntegerField()
    book_id = models.IntegerField()
    rating = models.SmallIntegerField()  # 1-5
    comment = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("customer_id", "book_id")

    def __str__(self) -> str:
        return f"Review(customer={self.customer_id}, book={self.book_id}, rating={self.rating})"
