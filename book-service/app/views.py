from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Book
from app.serializers import BookSerializer


class BookListCreate(APIView):
    """List all books or create a new book."""

    def get(self, request) -> Response:
        books = Book.objects.all()
        query = request.GET.get("q", "").strip()
        category_id = request.GET.get("category_id", "").strip()
        stock_filter = request.GET.get("stock", "").strip()
        sort = request.GET.get("sort", "").strip()

        if query:
            books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))
        if category_id:
            books = books.filter(catalog_id=category_id)
        if stock_filter == "in":
            books = books.filter(stock__gt=0)
        elif stock_filter == "out":
            books = books.filter(stock__lte=0)

        sort_map = {
            "price-asc": "price",
            "price-desc": "-price",
            "title-asc": "title",
            "title-desc": "-title",
            "newest": "-created_at",
            "stock-desc": "-stock",
        }
        books = books.order_by(sort_map.get(sort, "-created_at"))
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request) -> Response:
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookDetail(APIView):
    """Retrieve, update, or delete a book."""

    def get(self, request, pk: int) -> Response:
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book)
        return Response(serializer.data)

    def put(self, request, pk: int) -> Response:
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
