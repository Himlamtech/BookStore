from django.urls import path

from app.views import ReviewCreate, ReviewDelete, ReviewsByBook, ReviewsByCustomer

urlpatterns = [
    path("reviews/", ReviewCreate.as_view()),
    path("reviews/<int:pk>/", ReviewDelete.as_view()),
    path("reviews/book/<int:book_id>/", ReviewsByBook.as_view()),
    path("reviews/customer/<int:customer_id>/", ReviewsByCustomer.as_view()),
]
