import os

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Review
from app.serializers import ReviewSerializer

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")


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

        try:
            resp = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
            resp.raise_for_status()
        except requests.RequestException:
            return Response(
                {"error": "Order service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        purchased = False
        for order in resp.json():
            if int(order.get("customer_id", 0)) != int(customer_id):
                continue
            for item in order.get("items", []):
                if int(item.get("book_id", 0)) == int(book_id):
                    purchased = True
                    break
            if purchased:
                break

        if not purchased:
            return Response(
                {"error": "Customer can only review books they have purchased"},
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
    """Delete a review."""

    def delete(self, request, pk: int) -> Response:
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
