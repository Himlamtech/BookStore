from __future__ import annotations

from statistics import mean
from typing import Any

from app.clients import fetch_books, fetch_categories, fetch_reviews_for_book
from app.config import MIN_REVIEW_SAMPLE
from app.models import BookKnowledgeSnapshot
from app.vector_store import save_index


def _review_summary(reviews: list[dict[str, Any]]) -> tuple[str, float, int]:
    """Build a compact review summary for a book."""
    if not reviews:
        return "No public reviews yet.", 0.0, 0

    ratings = [
        int(review.get("rating", 0))
        for review in reviews
        if str(review.get("rating", "")).isdigit()
    ]
    average_rating = mean(ratings) if ratings else 0.0
    sampled_comments = [
        str(review.get("comment", "")).strip()
        for review in reviews
        if str(review.get("comment", "")).strip()
    ][: max(1, MIN_REVIEW_SAMPLE)]
    comment_summary = " | ".join(sampled_comments) if sampled_comments else "Readers left scores without detailed comments."
    summary = (
        f"Average rating {average_rating:.2f}/5 from {len(reviews)} reviews. "
        f"Reader signals: {comment_summary}"
    )
    return summary, float(average_rating), len(reviews)


def build_book_document(
    book: dict[str, Any],
    categories_by_id: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    """Build the knowledge document for a book."""
    book_id = int(book["id"])
    reviews = fetch_reviews_for_book(book_id)
    review_summary, average_rating, review_count = _review_summary(reviews)
    category = categories_by_id.get(int(book.get("catalog_id") or 0), {})
    category_name = str(category.get("name", "")).strip()
    category_description = str(category.get("description", "")).strip()
    summary = str(book.get("summary", "")).strip()

    document_text = "\n".join(
        [
            f"Title: {book.get('title', '')}",
            f"Author: {book.get('author', '')}",
            f"Category: {category_name or 'General'}",
            f"Category description: {category_description or 'N/A'}",
            f"Summary: {summary or 'No editorial summary yet.'}",
            f"Price: {book.get('price', '0')}",
            f"Stock: {book.get('stock', 0)}",
            f"Review summary: {review_summary}",
        ]
    )

    metadata = {
        "book_id": book_id,
        "title": str(book.get("title", "")).strip(),
        "author": str(book.get("author", "")).strip(),
        "category_name": category_name,
        "category_description": category_description,
        "summary": summary,
        "average_rating": average_rating,
        "review_count": review_count,
    }
    return {
        "document_text": document_text,
        "review_summary": review_summary,
        "average_rating": average_rating,
        "review_count": review_count,
        "metadata": metadata,
    }


def rebuild_knowledge_index() -> dict[str, Any]:
    """Refresh cached book knowledge snapshots and vector index."""
    books = fetch_books()
    categories = fetch_categories()
    categories_by_id = {
        int(category["id"]): category
        for category in categories
        if str(category.get("id", "")).isdigit()
    }

    texts: list[str] = []
    metadata: list[dict[str, Any]] = []
    processed_book_ids: set[int] = set()

    for book in books:
        payload = build_book_document(book, categories_by_id)
        book_id = int(book["id"])
        processed_book_ids.add(book_id)
        snapshot, _ = BookKnowledgeSnapshot.objects.update_or_create(
            book_id=book_id,
            defaults={
                "title": str(book.get("title", "")).strip(),
                "author": str(book.get("author", "")).strip(),
                "category_name": payload["metadata"]["category_name"],
                "category_description": payload["metadata"]["category_description"],
                "summary": payload["metadata"]["summary"],
                "review_summary": payload["review_summary"],
                "document_text": payload["document_text"],
                "average_rating": payload["average_rating"],
                "review_count": payload["review_count"],
                "metadata": payload["metadata"],
            },
        )
        texts.append(snapshot.document_text)
        metadata.append(snapshot.metadata)

    BookKnowledgeSnapshot.objects.exclude(book_id__in=processed_book_ids).delete()
    save_index(texts, metadata)
    return {
        "books_indexed": len(texts),
        "categories_loaded": len(categories),
    }
