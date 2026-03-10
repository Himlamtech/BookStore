from django.urls import path

from app.views import PaymentByOrder, PaymentCancel, PaymentConfirm, PaymentReserve

urlpatterns = [
    path("payments/reserve/", PaymentReserve.as_view()),
    path("payments/<int:pk>/confirm/", PaymentConfirm.as_view()),
    path("payments/<int:pk>/cancel/", PaymentCancel.as_view()),
    path("payments/<int:order_id>/", PaymentByOrder.as_view()),
]
