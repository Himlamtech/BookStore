import os
from decimal import Decimal

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Order, OrderItem
from app.serializers import OrderItemSerializer, OrderSerializer

PAY_SERVICE_URL = os.environ.get("PAY_SERVICE_URL", "http://pay-service:8000")
SHIP_SERVICE_URL = os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000")


class OrderListCreate(APIView):
    """List all orders or create a new order."""

    def get(self, request) -> Response:
        orders = Order.objects.all()
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request) -> Response:
        customer_id = request.data.get("customer_id")
        items_data = request.data.get("items", [])
        payment_method = request.data.get("payment_method", "CARD")
        shipping_address = request.data.get("shipping_address", "")

        if not customer_id or not items_data:
            return Response(
                {"error": "customer_id and items are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create order
        order = Order.objects.create(customer_id=customer_id, status="PENDING")

        total_amount = Decimal("0")
        for item in items_data:
            OrderItem.objects.create(
                order=order,
                book_id=item["book_id"],
                quantity=item["quantity"],
                unit_price=Decimal(str(item["unit_price"])),
            )
            total_amount += Decimal(str(item["unit_price"])) * item["quantity"]

        # Call pay-service to reserve payment
        try:
            pay_resp = requests.post(
                f"{PAY_SERVICE_URL}/payments/reserve/",
                json={
                    "order_id": order.id,
                    "amount": str(total_amount),
                    "method": payment_method,
                },
                timeout=5,
            )
            pay_resp.raise_for_status()
        except requests.RequestException:
            order.status = "CANCELLED"
            order.save()
            return Response(
                {"error": "Payment service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Call ship-service to reserve shipment
        try:
            ship_resp = requests.post(
                f"{SHIP_SERVICE_URL}/shipments/reserve/",
                json={"order_id": order.id, "address": shipping_address},
                timeout=5,
            )
            ship_resp.raise_for_status()
        except requests.RequestException:
            order.status = "CANCELLED"
            order.save()
            # Compensate: cancel payment
            try:
                pay_data = pay_resp.json()
                requests.post(
                    f"{PAY_SERVICE_URL}/payments/{pay_data['id']}/cancel/",
                    timeout=5,
                )
            except requests.RequestException:
                pass
            return Response(
                {"error": "Shipping service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Confirm order
        order.status = "CONFIRMED"
        order.save()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderDetail(APIView):
    """Retrieve a single order."""

    def get(self, request, pk: int) -> Response:
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderSerializer(order)
        return Response(serializer.data)


class OrderStatusUpdate(APIView):
    """Update order status."""

    def put(self, request, pk: int) -> Response:
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status")
        if new_status not in ("PENDING", "CONFIRMED", "CANCELLED"):
            return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save()
        serializer = OrderSerializer(order)
        return Response(serializer.data)
