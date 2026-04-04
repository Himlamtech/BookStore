from __future__ import annotations

from typing import Any

from app.ai import generate_answer
from app.clients import ServiceClientError
from app.config import RAG_TOP_K
from app.indexing_service import rebuild_knowledge_index
from app.models import CustomerBehaviorProfile
from app.vector_store import search_index


def ensure_index_ready() -> dict[str, Any]:
    """Ensure a vector index exists before querying."""
    results = search_index("health check", 1)
    if results:
        return {"reindexed": False}
    reindex_payload = rebuild_knowledge_index()
    return {"reindexed": True, **reindex_payload}


def _fallback_answer(question: str, results: list[dict[str, Any]]) -> str:
    """Produce a grounded non-LLM answer when generation is unavailable."""
    if not results:
        return (
            "Tôi chưa tìm thấy sách phù hợp trong catalog hiện tại cho câu hỏi này. "
            "Bạn hãy thử nêu rõ chủ đề, tác giả hoặc danh mục mong muốn."
        )

    lines = [
        f"Tôi tìm thấy {len(results)} kết quả gần nhất cho câu hỏi: {question}",
    ]
    for item in results[:3]:
        lines.append(
            (
                f"- {item.get('title', 'Unknown')} bởi {item.get('author', 'Unknown')}, "
                f"danh mục {item.get('category_name', 'General')}, "
                f"điểm trung bình {float(item.get('average_rating', 0.0)):.1f}/5."
            )
        )
    lines.append("Bạn có thể mở chi tiết từng sách để xem thêm và so sánh.")
    return "\n".join(lines)


def answer_catalog_question(
    question: str,
    customer_id: int | None = None,
    book_id: int | None = None,
) -> dict[str, Any]:
    """Answer a RAG query grounded on bookstore data."""
    ensure_index_ready()
    results = search_index(question, RAG_TOP_K)
    if book_id is not None:
        filtered = [
            item for item in results if int(item.get("book_id", 0)) == book_id
        ]
        if filtered:
            results = filtered

    profile_summary = ""
    if customer_id is not None:
        profile = CustomerBehaviorProfile.objects.filter(customer_id=customer_id).first()
        if profile is not None:
            profile_summary = profile.profile_summary

    context_blocks = []
    for item in results:
        context_blocks.append(
            (
                f"Book #{item.get('book_id')}: {item.get('title')} by {item.get('author')}. "
                f"Category: {item.get('category_name')}. "
                f"Summary: {item.get('summary') or 'No summary'}. "
                f"Average rating: {float(item.get('average_rating', 0.0)):.1f}/5 from "
                f"{int(item.get('review_count', 0))} reviews."
            )
        )

    system_prompt = (
        "You are the Bookstore AI assistant. Answer in Vietnamese. "
        "Only use the provided bookstore context. "
        "Do not invent books, authors, categories, or stock details. "
        "If context is insufficient, say what is missing."
    )
    user_prompt = "\n".join(
        [
            f"Question: {question}",
            f"Customer profile: {profile_summary or 'No customer profile provided.'}",
            "Context:",
            "\n".join(context_blocks) or "No relevant books found.",
        ]
    )

    generation = generate_answer(system_prompt, user_prompt)
    answer = (
        generation["content"].strip()
        if generation.get("generated") and generation.get("content")
        else _fallback_answer(question, results)
    )

    return {
        "answer": answer,
        "sources": results,
        "matched_books": [int(item["book_id"]) for item in results],
        "citations": [
            {
                "book_id": int(item["book_id"]),
                "title": item.get("title", ""),
            }
            for item in results
        ],
        "model_used": generation.get("model_used", ""),
        "fallback_used": bool(generation.get("fallback_used", False)),
        "grounded": True,
    }


def reindex_catalog() -> dict[str, Any]:
    """Rebuild the RAG index and surface downstream failures clearly."""
    try:
        payload = rebuild_knowledge_index()
    except ServiceClientError as exc:
        return {
            "ok": False,
            "error": str(exc),
        }
    return {
        "ok": True,
        **payload,
    }
