import os

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Review
from app.serializers import ReviewSerializer

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
SHIP_SERVICE_URL = os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000")


def _has_delivered_purchase(customer_id: int, book_id: int) -> tuple[bool, str | None]:
    """Check whether a customer received the given book in a delivered order."""
    try:
        resp = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
        resp.raise_for_status()
    except requests.RequestException:
        return False, "Order service unavailable"

    for order in resp.json():
        if int(order.get("customer_id", 0)) != customer_id:
            continue

        has_book = any(int(item.get("book_id", 0)) == book_id for item in order.get("items", []))
        if not has_book:
            continue

        try:
            shipment_resp = requests.get(
                f"{SHIP_SERVICE_URL}/shipments/{int(order.get('id', 0))}/",
                timeout=5,
            )
            shipment_resp.raise_for_status()
        except requests.RequestException:
            return False, "Shipment service unavailable"

        shipments = shipment_resp.json()
        if any(shipment.get("status") == "DELIVERED" for shipment in shipments):
            return True, None

    return False, None


class ReviewList(APIView):
    """List all reviews with optional filters."""

    def get(self, request) -> Response:
        reviews = Review.objects.all().order_by("-created_at")
        customer_id = request.GET.get("customer_id", "").strip()
        book_id = request.GET.get("book_id", "").strip()

        if customer_id:
            reviews = reviews.filter(customer_id=customer_id)
        if book_id:
            reviews = reviews.filter(book_id=book_id)

        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewCreate(APIView):
    """Submit a new review."""

    def post(self, request) -> Response:
        customer_id = request.data.get("customer_id")
        book_id = request.data.get("book_id")
        if not customer_id or not book_id:
            return Response(
                {"error": "customer_id and book_id are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        delivered, error = _has_delivered_purchase(int(customer_id), int(book_id))
        if error is not None:
            return Response({"error": error}, status=status.HTTP_502_BAD_GATEWAY)
        if not delivered:
            return Response(
                {"error": "Customer can only review books from delivered orders"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Review.objects.filter(customer_id=customer_id, book_id=book_id).exists():
            return Response(
                {"error": "Customer has already reviewed this book"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewsByBook(APIView):
    """Get all reviews for a book."""

    def get(self, request, book_id: int) -> Response:
        reviews = Review.objects.filter(book_id=book_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewsByCustomer(APIView):
    """Get all reviews by a customer."""

    def get(self, request, customer_id: int) -> Response:
        reviews = Review.objects.filter(customer_id=customer_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewDelete(APIView):
    """Update or delete a review."""

    def put(self, request, pk: int) -> Response:
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
