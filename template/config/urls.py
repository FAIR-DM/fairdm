"""URL configuration for the portal."""

from django.urls import include, path

urlpatterns = [
    path("", include("fairdm.conf.urls")),
]
