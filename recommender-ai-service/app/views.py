import os
from collections import defaultdict

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
COMMENT_RATE_SERVICE_URL = os.environ.get(
    "COMMENT_RATE_SERVICE_URL", "http://comment-rate-service:8000"
)
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")


class Recommendations(APIView):
    """Get book recommendations for a customer.

    Algorithm (MVP):
    1. Fetch all books the customer has ordered.
    2. Fetch all reviews, compute average rating per book.
    3. Return top-rated books the customer has NOT purchased.
    """

    def get(self, request, customer_id: int) -> Response:
        # Get customer's purchased book IDs
        purchased_book_ids: set[int] = set()
        try:
            resp = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
            resp.raise_for_status()
            for order in resp.json():
                if order.get("customer_id") == customer_id:
                    for item in order.get("items", []):
                        purchased_book_ids.add(item["book_id"])
        except requests.RequestException:
            pass  # If order-service is down, recommend without purchase filter

        # Get all books
        all_books: list[dict] = []
        try:
            resp = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            resp.raise_for_status()
            all_books = resp.json()
        except requests.RequestException:
            return Response(
                {"error": "Book service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Get average ratings
        ratings: dict[int, list[int]] = defaultdict(list)
        try:
            for book in all_books:
                book_id = book["id"]
                resp = requests.get(
                    f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/",
                    timeout=5,
                )
                if resp.status_code == 200:
                    for review in resp.json():
                        ratings[book_id].append(review["rating"])
        except requests.RequestException:
            pass

        # Compute average and sort
        book_scores: list[tuple[int, float]] = []
        for book in all_books:
            bid = book["id"]
            if bid not in purchased_book_ids:
                avg = (
                    sum(ratings[bid]) / len(ratings[bid])
                    if ratings.get(bid)
                    else 0.0
                )
                book_scores.append((bid, avg))

        book_scores.sort(key=lambda x: x[1], reverse=True)
        recommended_ids = [bid for bid, _ in book_scores[:10]]

        return Response({
            "customer_id": customer_id,
            "recommended_book_ids": recommended_ids,
        })
