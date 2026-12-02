"""The addresses of the steps a person goes through to set up their profile."""

from django.urls import path

from . import organization_views, review_views, views

app_name = "onboarding"

urlpatterns = [
    path("welcome/", views.StepsIndexView.as_view(), name="index"),
    path("welcome/later/", views.FinishLaterView.as_view(), name="later"),
    path("welcome/name/", views.NameStepView.as_view(), name="name"),
    path(
        "welcome/where-you-work/",
        views.AffiliationsStepView.as_view(),
        name="affiliations",
    ),
    path(
        "welcome/personal-identifiers/",
        views.IdentifiersStepView.as_view(),
        name="identifiers",
    ),
    path("welcome/is-this-you/", views.ProfilesStepView.as_view(), name="profiles"),
    path("welcome/about-you/", views.AboutStepView.as_view(), name="about"),
    path("welcome/confirm/", views.ConfirmStepView.as_view(), name="confirm"),
    path(
        "invitation/<uuid:token>/",
        views.InvitationView.as_view(),
        name="invitation",
    ),
    path(
        "invitation/<uuid:token>/thanks/",
        views.InvitationAnsweredView.as_view(),
        name="invitation-answered",
    ),
    path("account-center/identity/", views.IdentityView.as_view(), name="identity"),
    path(
        "manage/organizations/",
        organization_views.ManageOrganizationsView.as_view(),
        name="organization-manage",
    ),
    path(
        "manage/organizations/pick/",
        organization_views.OrganizationPickView.as_view(),
        name="organization-pick",
    ),
    path(
        "manage/organizations/new/",
        organization_views.NewOrganizationView.as_view(),
        name="organization-new",
    ),
    path(
        "manage/organizations/<str:uuid>/",
        organization_views.TakeControlView.as_view(),
        name="organization-take-control",
    ),
    path(
        "manage/organizations/<str:uuid>/people/",
        organization_views.OrganizationPeopleView.as_view(),
        name="organization-people",
    ),
    path(
        "review/requests/",
        review_views.ReviewRequestsView.as_view(),
        name="review-requests",
    ),
]
