from django.urls import path

from app.views import ShipmentByOrder, ShipmentCancel, ShipmentList, ShipmentReserve, ShipmentStatusUpdate

urlpatterns = [
    path("shipments/", ShipmentList.as_view()),
    path("shipments/reserve/", ShipmentReserve.as_view()),
    path("shipments/<int:pk>/status/", ShipmentStatusUpdate.as_view()),
    path("shipments/<int:pk>/cancel/", ShipmentCancel.as_view()),
    path("shipments/<int:order_id>/", ShipmentByOrder.as_view()),
]
