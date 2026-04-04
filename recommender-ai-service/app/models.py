from django.db import models


class BookKnowledgeSnapshot(models.Model):
    """Cached knowledge document for a single book."""

    book_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    category_name = models.CharField(max_length=255, blank=True, default="")
    category_description = models.TextField(blank=True, default="")
    summary = models.TextField(blank=True, default="")
    review_summary = models.TextField(blank=True, default="")
    document_text = models.TextField()
    average_rating = models.FloatField(default=0.0)
    review_count = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"BookKnowledgeSnapshot(book_id={self.book_id}, title={self.title})"


class CustomerBehaviorProfile(models.Model):
    """Cached semantic profile computed from customer interactions."""

    customer_id = models.IntegerField(unique=True)
    profile_text = models.TextField(blank=True, default="")
    profile_vector = models.JSONField(default=list, blank=True)
    profile_summary = models.TextField(blank=True, default="")
    signal_summary = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"CustomerBehaviorProfile(customer_id={self.customer_id})"


class RecommendationCache(models.Model):
    """Latest recommendation payload for a customer."""

    customer_id = models.IntegerField(unique=True)
    mode = models.CharField(max_length=32, default="personalized")
    recommended_book_ids = models.JSONField(default=list, blank=True)
    explanations = models.JSONField(default=list, blank=True)
    scores = models.JSONField(default=list, blank=True)
    profile_summary = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"RecommendationCache(customer_id={self.customer_id}, mode={self.mode})"
