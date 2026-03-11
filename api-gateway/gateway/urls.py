from django.urls import path

from gateway.views import book_list, customer_list, home, order_list, view_cart

urlpatterns = [
    path("", home),
    path("books/", book_list),
    path("customers/", customer_list),
    path("cart/<int:customer_id>/", view_cart),
    path("orders/", order_list),
]
