from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.config import INDEX_PATH, VECTOR_DIR

if TYPE_CHECKING:
    import numpy as np


def _load_numpy():
    """Load numpy lazily to keep Django startup fast."""
    import numpy as np

    return np


def _load_joblib():
    """Load joblib lazily to keep Django startup fast."""
    import joblib

    return joblib


def _load_vectorizer_components():
    """Load TF-IDF dependencies only when vector operations are needed."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize

    return TfidfVectorizer, normalize


def ensure_vector_dir() -> None:
    """Ensure the vector store directory exists."""
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)


def encode_texts(texts: list[str]) -> np.ndarray:
    """Encode texts into normalized TF-IDF vectors."""
    np = _load_numpy()
    if not texts:
        return np.zeros((0, 1), dtype="float32")
    TfidfVectorizer, normalize = _load_vectorizer_components()
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=4000,
        strip_accents="unicode",
    )
    matrix = vectorizer.fit_transform(texts).toarray().astype("float32")
    return normalize(matrix, norm="l2")


def save_index(texts: list[str], metadata: list[dict[str, Any]]) -> None:
    """Persist TF-IDF vectors and metadata to disk."""
    ensure_vector_dir()
    if not texts:
        if INDEX_PATH.exists():
            INDEX_PATH.unlink()
        return

    TfidfVectorizer, normalize = _load_vectorizer_components()
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=4000,
        strip_accents="unicode",
    )
    vectors = vectorizer.fit_transform(texts).toarray().astype("float32")
    vectors = normalize(vectors, norm="l2")
    if vectors.size == 0:
        if INDEX_PATH.exists():
            INDEX_PATH.unlink()
        return

    joblib = _load_joblib()
    joblib.dump(
        {
            "vectorizer": vectorizer,
            "vectors": vectors,
            "metadata": metadata,
        },
        INDEX_PATH,
    )


def load_index() -> dict[str, Any] | None:
    """Load the persisted TF-IDF index if available."""
    if not INDEX_PATH.exists():
        return None
    joblib = _load_joblib()
    payload = joblib.load(INDEX_PATH)
    return payload if isinstance(payload, dict) else None


def search_index(query: str, top_k: int) -> list[dict[str, Any]]:
    """Search the persisted index."""
    np = _load_numpy()
    _, normalize = _load_vectorizer_components()
    payload = load_index()
    if payload is None:
        return []
    vectorizer = payload["vectorizer"]
    vectors = payload["vectors"]
    metadata = payload["metadata"]

    query_vector = vectorizer.transform([query]).toarray().astype("float32")
    query_vector = normalize(query_vector, norm="l2")
    scores = np.dot(vectors, query_vector[0])
    ranked_positions = np.argsort(scores)[::-1][:top_k]
    results: list[dict[str, Any]] = []
    for position in ranked_positions:
        if position < 0 or position >= len(metadata):
            continue
        item = dict(metadata[position])
        item["score"] = float(scores[position])
        results.append(item)
    return results
