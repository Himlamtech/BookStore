from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Review
from app.serializers import ReviewSerializer


class ReviewCreate(APIView):
    """Submit a new review."""

    def post(self, request) -> Response:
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
