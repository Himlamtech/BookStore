from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Payment
from app.serializers import PaymentSerializer


class PaymentReserve(APIView):
    """Reserve a payment for an order."""

    def post(self, request) -> Response:
        order_id = request.data.get("order_id")
        amount = request.data.get("amount")
        method = request.data.get("method", "CARD")

        if not order_id or not amount:
            return Response(
                {"error": "order_id and amount are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = Payment.objects.create(
            order_id=order_id,
            amount=amount,
            method=method,
            status="RESERVED",
        )
        serializer = PaymentSerializer(payment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PaymentConfirm(APIView):
    """Confirm a reserved payment."""

    def post(self, request, pk: int) -> Response:
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        payment.status = "CONFIRMED"
        payment.save()
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)


class PaymentCancel(APIView):
    """Cancel a payment (saga compensation)."""

    def post(self, request, pk: int) -> Response:
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        payment.status = "CANCELLED"
        payment.save()
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)


class PaymentByOrder(APIView):
    """Get payment for an order."""

    def get(self, request, order_id: int) -> Response:
        payments = Payment.objects.filter(order_id=order_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
