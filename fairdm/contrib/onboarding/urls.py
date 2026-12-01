"""The addresses of the steps a person goes through to set up their profile."""

from django.urls import path

from . import views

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
    path("welcome/about-you/", views.AboutStepView.as_view(), name="about"),
    path("welcome/confirm/", views.ConfirmStepView.as_view(), name="confirm"),
]
