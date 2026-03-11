from django.urls import path

from app.views import ManagerDetail, ManagerListCreate

urlpatterns = [
    path("managers/", ManagerListCreate.as_view()),
    path("managers/<int:pk>/", ManagerDetail.as_view()),
]
