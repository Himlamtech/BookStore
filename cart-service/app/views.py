import os

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Cart, CartItem
from app.serializers import CartItemSerializer, CartSerializer

BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")


def _fetch_book(book_id: int) -> tuple[dict | None, str | None]:
    """Fetch a book snapshot from book-service."""
    try:
        resp = requests.get(f"{BOOK_SERVICE_URL}/books/{book_id}/", timeout=5)
        resp.raise_for_status()
        return resp.json(), None
    except requests.RequestException:
        return None, "Book not found or book-service unavailable"


class CartCreate(APIView):
    """Create a cart for a customer."""

    def post(self, request) -> Response:
        serializer = CartSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartDetail(APIView):
    """Get the cart for a customer."""

    def get(self, request, customer_id: int) -> Response:
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({"error": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class CartItemCreate(APIView):
    """Add an item to a cart. Validates book via book-service."""

    def post(self, request) -> Response:
        book_id = int(request.data.get("book_id", 0) or 0)
        quantity = int(request.data.get("quantity", 0) or 0)
        cart_id = int(request.data.get("cart", 0) or 0)

        if not book_id:
            return Response({"error": "book_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        if not cart_id:
            return Response({"error": "cart is required"}, status=status.HTTP_400_BAD_REQUEST)
        if quantity <= 0:
            return Response({"error": "quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

        book, error = _fetch_book(book_id)
        if error is not None or book is None:
            return Response(
                {"error": error},
                status=status.HTTP_400_BAD_REQUEST,
            )

        available_stock = int(book.get("stock", 0))
        try:
            cart = Cart.objects.get(pk=cart_id)
        except Cart.DoesNotExist:
            return Response({"error": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)

        existing_item = CartItem.objects.filter(cart=cart, book_id=book_id).first()
        requested_quantity = quantity + (existing_item.quantity if existing_item else 0)
        if requested_quantity > available_stock:
            return Response(
                {"error": f"Only {available_stock} items left in stock"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if existing_item:
            existing_item.quantity = requested_quantity
            existing_item.save(update_fields=["quantity"])
            serializer = CartItemSerializer(existing_item)
            return Response(serializer.data)

        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartItemDetail(APIView):
    """Update or delete a cart item."""

    def put(self, request, pk: int) -> Response:
        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)

        quantity = int(request.data.get("quantity", 0) or 0)
        if quantity <= 0:
            return Response({"error": "quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

        book, error = _fetch_book(int(item.book_id))
        if error is not None or book is None:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

        available_stock = int(book.get("stock", 0))
        if quantity > available_stock:
            return Response(
                {"error": f"Only {available_stock} items left in stock"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CartItemSerializer(item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
