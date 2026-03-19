from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Shipment
from app.serializers import ShipmentSerializer


class ShipmentList(APIView):
    """List shipments with optional filters."""

    def get(self, request) -> Response:
        shipments = Shipment.objects.all().order_by("-created_at")
        status_filter = request.GET.get("status", "").strip().upper()
        order_id = request.GET.get("order_id", "").strip()

        if status_filter:
            shipments = shipments.filter(status=status_filter)
        if order_id:
            shipments = shipments.filter(order_id=order_id)

        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)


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

        shipment = Shipment.objects.create(order_id=order_id, address=address, status="PENDING")
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ShipmentStatusUpdate(APIView):
    """Advance or set shipment workflow status."""

    def post(self, request, pk: int) -> Response:
        return self.put(request, pk)

    def put(self, request, pk: int) -> Response:
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"error": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status", "").strip().upper()
        transitions = {
            "PENDING": {"PROCESSING"},
            "PROCESSING": {"SHIPPED"},
            "SHIPPED": {"DELIVERED"},
            "DELIVERED": set(),
            "CANCELLED": set(),
            "FAILED": set(),
        }
        if new_status not in transitions:
            return Response({"error": "Invalid shipment status"}, status=status.HTTP_400_BAD_REQUEST)
        if new_status != shipment.status and new_status not in transitions.get(shipment.status, set()):
            return Response(
                {"error": f"Cannot move shipment from {shipment.status} to {new_status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        shipment.status = new_status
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
