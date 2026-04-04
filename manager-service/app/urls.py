from django.urls import path

from app.views import ManagerDetail, ManagerListCreate, ReportOverview

urlpatterns = [
    path("managers/", ManagerListCreate.as_view()),
    path("managers/<int:pk>/", ManagerDetail.as_view()),
    path("reports/overview/", ReportOverview.as_view()),
]
