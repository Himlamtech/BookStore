from django.urls import path

from app.views import (
    PaymentByOrder,
    PaymentCancel,
    PaymentComplete,
    PaymentConfirm,
    PaymentList,
    PaymentReserve,
)

urlpatterns = [
    path("payments/", PaymentList.as_view()),
    path("payments/reserve/", PaymentReserve.as_view()),
    path("payments/<int:pk>/confirm/", PaymentConfirm.as_view()),
    path("payments/<int:pk>/complete/", PaymentComplete.as_view()),
    path("payments/<int:pk>/cancel/", PaymentCancel.as_view()),
    path("payments/<int:order_id>/", PaymentByOrder.as_view()),
]
