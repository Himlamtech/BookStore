from django.urls import path

from app.views import CartCreate, CartDetail, CartItemCreate, CartItemDetail

urlpatterns = [
    path("carts/", CartCreate.as_view()),
    path("carts/<int:customer_id>/", CartDetail.as_view()),
    path("cart-items/", CartItemCreate.as_view()),
    path("cart-items/<int:pk>/", CartItemDetail.as_view()),
]
