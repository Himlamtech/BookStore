from django.urls import path

from app.views import CurrentAccountView, LoginView, RegisterView

urlpatterns = [
    path("auth/register/", RegisterView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/me/", CurrentAccountView.as_view()),
]
