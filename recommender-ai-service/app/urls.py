from django.urls import path

from app.views import RecommendationExplain, Recommendations, RagQuery, RagReindex, RagStatus

urlpatterns = [
    path("recommendations/<int:customer_id>/", Recommendations.as_view()),
    path("recommendations/explain/", RecommendationExplain.as_view()),
    path("rag/query/", RagQuery.as_view()),
    path("rag/reindex/", RagReindex.as_view()),
    path("rag/status/", RagStatus.as_view()),
]
