"""URL routes for the measurement pages that are not plugins."""

from django.urls import re_path

from .views import FormerAddressRedirect

urlpatterns = [
    re_path(
        r"^measurement/(?P<uuid>[^/]+)/(?P<rest>.*)$",
        FormerAddressRedirect.as_view(),
    ),
]
