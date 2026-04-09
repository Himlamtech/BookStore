from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from app.clients import ServiceClientError, fetch_books, fetch_categories, fetch_orders, fetch_reviews
from app.config import RECOMMENDATION_LIMIT
from app.models import CustomerBehaviorProfile, RecommendationCache

if TYPE_CHECKING:
    import numpy as np


def _parse_iso_datetime(raw_value: str) -> datetime | None:
    """Parse an ISO-ish datetime string."""
    try:
        normalized = raw_value.replace("Z", "+00:00")
        parsed = datetime.fromisoformat(normalized)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def _recency_weight(created_at: str) -> float:
    """Convert timestamps into a soft recency multiplier."""
    parsed = _parse_iso_datetime(created_at)
    if parsed is None:
        return 1.0
    days_old = max(0.0, (datetime.now(timezone.utc) - parsed).total_seconds() / 86400.0)
    return max(0.55, 1.75 - (days_old / 180.0))


def _book_text(
    book: dict[str, Any],
    categories_by_id: dict[int, dict[str, Any]],
    reviews_by_book: dict[int, list[dict[str, Any]]],
) -> str:
    """Create the semantic text used for book embeddings."""
    category = categories_by_id.get(int(book.get("catalog_id") or 0), {})
    review_comments = [
        str(review.get("comment", "")).strip()
        for review in reviews_by_book.get(int(book["id"]), [])
        if str(review.get("comment", "")).strip()
    ][:3]
    return "\n".join(
        [
            f"Title: {book.get('title', '')}",
            f"Author: {book.get('author', '')}",
            f"Summary: {book.get('summary', '') or 'No summary'}",
            f"Category: {category.get('name', 'General')}",
            f"Category description: {category.get('description', '')}",
            f"Reader comments: {' | '.join(review_comments) if review_comments else 'No comments'}",
        ]
    )


def _safe_average(values: list[float]) -> float:
    """Return the arithmetic mean or zero."""
    return float(sum(values) / len(values)) if values else 0.0


def _profile_summary(
    purchased_titles: list[str],
    liked_titles: list[str],
    category_counter: Counter[str],
) -> str:
    """Build a short customer profile summary."""
    top_categories = ", ".join(
        category for category, _ in category_counter.most_common(3) if category
    ) or "general reading"
    liked = ", ".join(liked_titles[:3]) or "no strongly rated books yet"
    purchased = ", ".join(purchased_titles[:3]) or "no purchases yet"
    return (
        f"Customer tends to browse {top_categories}. "
        f"Recent owned books: {purchased}. Positive signals: {liked}."
    )


def _empty_recommendation_payload(customer_id: int, *, mode: str) -> dict[str, Any]:
    """Return a stable empty recommendation payload."""
    return {
        "customer_id": customer_id,
        "recommended_book_ids": [],
        "recommendations": [],
        "mode": mode,
        "profile_summary": "Recommendation data is temporarily unavailable.",
        "fallback_used": True,
    }


def get_cached_recommendations(customer_id: int) -> dict[str, Any] | None:
    """Return the latest cached recommendation payload when available."""
    cache = RecommendationCache.objects.filter(customer_id=customer_id).first()
    if cache is None:
        return None
    return {
        "customer_id": customer_id,
        "recommended_book_ids": list(cache.recommended_book_ids),
        "recommendations": list(cache.explanations),
        "mode": cache.mode,
        "profile_summary": cache.profile_summary,
        "fallback_used": True,
        "cache_hit": True,
    }


def generate_recommendations(customer_id: int) -> dict[str, Any]:
    """Compute personalized recommendations for a customer."""
    import numpy as np

    from app.vector_store import encode_texts

    books = fetch_books()
    categories = fetch_categories()
    orders = fetch_orders()
    reviews = fetch_reviews()

    categories_by_id = {
        int(category["id"]): category
        for category in categories
        if str(category.get("id", "")).isdigit()
    }
    reviews_by_book: dict[int, list[dict[str, Any]]] = defaultdict(list)
    reviews_by_customer: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for review in reviews:
        book_id = int(review.get("book_id", 0))
        author_customer_id = int(review.get("customer_id", 0))
        if book_id > 0:
            reviews_by_book[book_id].append(review)
        if author_customer_id > 0:
            reviews_by_customer[author_customer_id].append(review)

    book_texts = [_book_text(book, categories_by_id, reviews_by_book) for book in books]
    if not book_texts:
        return {
            "customer_id": customer_id,
            "recommended_book_ids": [],
            "recommendations": [],
            "mode": "empty_catalog",
            "profile_summary": "Catalog is empty.",
        }

    book_vectors = encode_texts(book_texts)
    books_by_id = {int(book["id"]): book for book in books}

    purchased_book_ids: set[int] = set()
    signal_vectors: list[np.ndarray] = []
    signal_weights: list[float] = []
    purchased_titles: list[str] = []
    liked_titles: list[str] = []
    category_counter: Counter[str] = Counter()

    for order in orders:
        if int(order.get("customer_id", 0)) != customer_id:
            continue
        recency = _recency_weight(str(order.get("created_at", "")))
        for item in order.get("items", []):
            book_id = int(item.get("book_id", 0))
            quantity = max(1, int(item.get("quantity", 1)))
            book = books_by_id.get(book_id)
            if book is None:
                continue
            purchased_book_ids.add(book_id)
            purchased_titles.append(str(book.get("title", "")).strip())
            category_name = str(
                categories_by_id.get(int(book.get("catalog_id") or 0), {}).get("name", "")
            ).strip()
            if category_name:
                category_counter[category_name] += quantity
            index = next(
                candidate_index
                for candidate_index, candidate in enumerate(books)
                if int(candidate["id"]) == book_id
            )
            signal_vectors.append(book_vectors[index])
            signal_weights.append((1.0 + (0.6 * quantity)) * recency)

    for review in reviews_by_customer.get(customer_id, []):
        book_id = int(review.get("book_id", 0))
        if book_id not in books_by_id:
            continue
        rating = int(review.get("rating", 0))
        if rating >= 4:
            liked_titles.append(str(books_by_id[book_id].get("title", "")).strip())
        index = next(
            candidate_index
            for candidate_index, candidate in enumerate(books)
            if int(candidate["id"]) == book_id
        )
        signal_vectors.append(book_vectors[index])
        signal_weights.append(max(0.25, rating / 2.0))

    if signal_vectors:
        weighted = np.average(
            np.vstack(signal_vectors),
            axis=0,
            weights=np.asarray(signal_weights, dtype="float32"),
        )
        norm = np.linalg.norm(weighted)
        user_vector = weighted / norm if norm else weighted
        mode = "personalized"
    else:
        user_vector = np.mean(book_vectors, axis=0)
        norm = np.linalg.norm(user_vector)
        user_vector = user_vector / norm if norm else user_vector
        mode = "cold_start"

    popularity_scores = {
        int(book["id"]): len(reviews_by_book.get(int(book["id"]), []))
        for book in books
    }
    average_ratings = {
        int(book["id"]): _safe_average(
            [
                float(review.get("rating", 0))
                for review in reviews_by_book.get(int(book["id"]), [])
                if str(review.get("rating", "")).isdigit()
            ]
        )
        for book in books
    }

    recommendations: list[dict[str, Any]] = []
    for index, book in enumerate(books):
        book_id = int(book["id"])
        if book_id in purchased_book_ids:
            continue
        similarity = float(np.dot(user_vector, book_vectors[index]))
        rating_boost = average_ratings.get(book_id, 0.0) / 5.0
        popularity_boost = min(1.0, popularity_scores.get(book_id, 0) / 10.0)
        final_score = similarity + (0.12 * rating_boost) + (0.08 * popularity_boost)
        category_name = str(
            categories_by_id.get(int(book.get("catalog_id") or 0), {}).get("name", "")
        ).strip()
        reasons = []
        if category_name and category_name in category_counter:
            reasons.append(f"Trung khớp sở thích ở nhóm {category_name}")
        if average_ratings.get(book_id, 0.0) >= 4.0:
            reasons.append(
                f"Được độc giả đánh giá tốt ({average_ratings.get(book_id, 0.0):.1f}/5)"
            )
        if not reasons:
            reasons.append("Nội dung và tín hiệu đánh giá gần với hồ sơ đọc hiện tại")
        recommendations.append(
            {
                "book_id": book_id,
                "score": round(final_score, 4),
                "reason": ". ".join(reasons),
            }
        )

    recommendations.sort(key=lambda item: item["score"], reverse=True)
    top_recommendations = recommendations[:RECOMMENDATION_LIMIT]
    profile_summary = _profile_summary(purchased_titles, liked_titles, category_counter)

    CustomerBehaviorProfile.objects.update_or_create(
        customer_id=customer_id,
        defaults={
            "profile_text": profile_summary,
            "profile_vector": [float(value) for value in user_vector.tolist()],
            "profile_summary": profile_summary,
            "signal_summary": top_recommendations[:5],
        },
    )
    RecommendationCache.objects.update_or_create(
        customer_id=customer_id,
        defaults={
            "mode": mode,
            "recommended_book_ids": [item["book_id"] for item in top_recommendations],
            "explanations": top_recommendations,
            "scores": top_recommendations,
            "profile_summary": profile_summary,
        },
    )

    return {
        "customer_id": customer_id,
        "recommended_book_ids": [item["book_id"] for item in top_recommendations],
        "recommendations": top_recommendations,
        "mode": mode,
        "profile_summary": profile_summary,
        "fallback_used": False,
    }


def get_recommendations_payload(customer_id: int) -> dict[str, Any]:
    """Return recommendations with cache and empty-state fallback."""
    try:
        return generate_recommendations(customer_id)
    except ServiceClientError:
        cached_payload = get_cached_recommendations(customer_id)
        if cached_payload is not None:
            return cached_payload
        return _empty_recommendation_payload(customer_id, mode="fallback_empty")


def explain_recommendation(customer_id: int, book_id: int) -> dict[str, Any]:
    """Return a single recommendation explanation."""
    payload = get_recommendations_payload(customer_id)
    explanation = next(
        (item for item in payload["recommendations"] if int(item["book_id"]) == book_id),
        None,
    )
    return {
        "customer_id": customer_id,
        "book_id": book_id,
        "profile_summary": payload["profile_summary"],
        "explanation": (
            explanation["reason"]
            if explanation is not None
            else "Cuốn sách này không nằm trong top gợi ý hiện tại."
        ),
        "mode": payload["mode"],
    }
