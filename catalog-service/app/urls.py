from django.urls import path

from app.views import CategoryDetail, CategoryListCreate

urlpatterns = [
    path("categories/", CategoryListCreate.as_view()),
    path("categories/<int:pk>/", CategoryDetail.as_view()),
]
