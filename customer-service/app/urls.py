from django.urls import path

from app.views import CustomerDetail, CustomerListCreate

urlpatterns = [
    path("customers/", CustomerListCreate.as_view()),
    path("customers/<int:pk>/", CustomerDetail.as_view()),
]
