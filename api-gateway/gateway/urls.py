from django.urls import path

from gateway.views import (
    book_detail,
    book_list,
    category_list,
    customer_list,
    home,
    manager_list,
    order_list,
    payment_list,
    recommendation_list,
    review_list,
    shipment_list,
    staff_list,
    view_cart,
)

urlpatterns = [
    path("", home),
    path("books/", book_list),
    path("books/<int:book_id>/", book_detail),
    path("categories/", category_list),
    path("customers/", customer_list),
    path("cart/<int:customer_id>/", view_cart),
    path("orders/", order_list),
    path("payments/", payment_list),
    path("shipments/", shipment_list),
    path("reviews/", review_list),
    path("recommendations/", recommendation_list),
    path("staff/", staff_list),
    path("managers/", manager_list),
]
