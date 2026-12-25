"""The portal's addresses with the addon's included, as ``fairdm.conf.urls`` does for a portal."""

from django.urls import include, path

urlpatterns = [
    path("", include("loans.urls")),
    path("", include("fairdm.conf.urls")),
]
