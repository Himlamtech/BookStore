from django.urls import path

from app.views import ShipmentByOrder, ShipmentCancel, ShipmentConfirm, ShipmentReserve

urlpatterns = [
    path("shipments/reserve/", ShipmentReserve.as_view()),
    path("shipments/<int:pk>/confirm/", ShipmentConfirm.as_view()),
    path("shipments/<int:pk>/cancel/", ShipmentCancel.as_view()),
    path("shipments/<int:order_id>/", ShipmentByOrder.as_view()),
]
