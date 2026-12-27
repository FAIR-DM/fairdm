"""URL configuration for contributors."""

from django.urls import include, path

from .views.organization import OrganizationListView
from .views.person import PersonListView
from .views.team import TeamView

urlpatterns = [
    path(
        "community/",
        include(
            [
                path("people/", PersonListView.as_view(), name="people-list"),
                path(
                    "organizations/",
                    OrganizationListView.as_view(),
                    name="organization-list",
                ),
                path("team/", TeamView.as_view(), name="team"),
            ]
        ),
    ),
]
