from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("RECOMMENDER_DATA_DIR", BASE_DIR / "runtime_data"))
VECTOR_DIR = Path(os.environ.get("VECTOR_STORE_PATH", DATA_DIR / "vectorstore"))
INDEX_PATH = VECTOR_DIR / "book_knowledge.joblib"

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
COMMENT_RATE_SERVICE_URL = os.environ.get(
    "COMMENT_RATE_SERVICE_URL",
    "http://comment-rate-service:8000",
)
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8000")
INTERNAL_SERVICE_TOKEN = os.environ.get(
    "INTERNAL_SERVICE_TOKEN",
    "bookstore-internal-token",
).strip()

CEREBRAS_API_KEYS = [
    candidate.strip()
    for candidate in os.environ.get("CEREBRAS_API_KEY", "").split(",")
    if candidate.strip()
]
CEREBRAS_PRIMARY_MODEL = os.environ.get(
    "CEREBRAS_PRIMARY_MODEL",
    "qwen-3-235b-a22b-instruct-2507",
).strip()
CEREBRAS_FALLBACK_MODEL = os.environ.get(
    "CEREBRAS_FALLBACK_MODEL",
    "llama3.1-8b",
).strip()
AI_GENERATION_TIMEOUT_SECONDS = float(os.environ.get("AI_GENERATION_TIMEOUT_SECONDS", "6"))

EMBEDDING_MODEL_NAME = os.environ.get(
    "EMBEDDING_MODEL",
    "tfidf-default",
).strip()
RAG_TOP_K = int(os.environ.get("RAG_TOP_K", "5"))
RECOMMENDATION_LIMIT = int(os.environ.get("RECOMMENDATION_LIMIT", "10"))
MIN_REVIEW_SAMPLE = int(os.environ.get("REVIEW_SUMMARY_SAMPLE", "3"))
