from django.db import models


class Category(models.Model):
    """Book category / catalog entry."""

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return self.name
