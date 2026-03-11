from rest_framework import serializers

from app.models import Manager


class ManagerSerializer(serializers.ModelSerializer):
    """Serializer for Manager model."""

    class Meta:
        model = Manager
        fields = "__all__"
