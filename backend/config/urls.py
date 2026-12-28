from django.contrib import admin
from django.urls import include, path

from marketplace.views import health, health_ready

urlpatterns = [
    path("health/", health),
    path("health/ready/", health_ready),
    path("admin/", admin.site.urls),
    path("api/", include("marketplace.urls")),
]
