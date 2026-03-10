from rest_framework import serializers

from app.models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    """Serializer for Shipment model."""

    class Meta:
        model = Shipment
        fields = "__all__"
