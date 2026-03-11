from rest_framework import serializers

from app.models import Staff


class StaffSerializer(serializers.ModelSerializer):
    """Serializer for Staff model."""

    class Meta:
        model = Staff
        fields = "__all__"
