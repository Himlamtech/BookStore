from django.urls import path

from app.views import Recommendations

urlpatterns = [
    path("recommendations/<int:customer_id>/", Recommendations.as_view()),
]
