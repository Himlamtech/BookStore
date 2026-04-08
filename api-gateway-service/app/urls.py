from django.urls import path, re_path

from app.views import GatewayHealthView, UpstreamHealthView, ProxyView

urlpatterns = [
    path("health/", GatewayHealthView.as_view()),
    path("health/upstreams/", UpstreamHealthView.as_view()),
    re_path(r"^(?P<proxy_path>.+)$", ProxyView.as_view()),
]
