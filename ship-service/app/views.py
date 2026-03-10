from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Shipment
from app.serializers import ShipmentSerializer


class ShipmentReserve(APIView):
    """Reserve a shipment for an order."""

    def post(self, request) -> Response:
        order_id = request.data.get("order_id")
        address = request.data.get("address", "")

        if not order_id:
            return Response(
                {"error": "order_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        shipment = Shipment.objects.create(
            order_id=order_id,
            address=address,
            status="RESERVED",
        )
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ShipmentConfirm(APIView):
    """Confirm a shipment dispatch."""

    def post(self, request, pk: int) -> Response:
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"error": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        shipment.status = "SHIPPED"
        shipment.save()
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data)


class ShipmentCancel(APIView):
    """Cancel a shipment (saga compensation)."""

    def post(self, request, pk: int) -> Response:
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"error": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        shipment.status = "CANCELLED"
        shipment.save()
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data)


class ShipmentByOrder(APIView):
    """Get shipment status for an order."""

    def get(self, request, order_id: int) -> Response:
        shipments = Shipment.objects.filter(order_id=order_id)
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)
