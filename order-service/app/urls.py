from django.urls import path

from app.views import OrderDetail, OrderListCreate, OrderStatusUpdate

urlpatterns = [
    path("orders/", OrderListCreate.as_view()),
    path("orders/<int:pk>/", OrderDetail.as_view()),
    path("orders/<int:pk>/status/", OrderStatusUpdate.as_view()),
]
