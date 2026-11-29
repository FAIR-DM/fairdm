from django.urls import path

from . import views

app_name = "onboarding"

urlpatterns = [
    path("join/", views.JoinStart.as_view(), name="join"),
    path("join/email/", views.JoinEmail.as_view(), name="join-email"),
    path("join/orcid/", views.JoinOrcid.as_view(), name="join-orcid"),
    path("join/code/", views.JoinCode.as_view(), name="join-code"),
    path("join/mailbox/", views.Mailbox.as_view(), name="mailbox"),
    path("invitation/<uuid:token>/", views.InvitationView.as_view(), name="invitation"),
    path("invitation/<uuid:token>/answered/", views.InvitationAnswered.as_view(), name="invitation-answered"),
    path("invitation/<uuid:token>/email/", views.InvitationEmail.as_view(), name="invitation-email"),
    path("welcome/", views.Welcome.as_view(), name="welcome"),
    path("welcome/later/", views.FinishLater.as_view(), name="welcome-later"),
    path("welcome/name/", views.NameStep.as_view(), name="welcome-name"),
    path("welcome/is-this-you/", views.ProfilesStep.as_view(), name="welcome-profiles"),
    path("welcome/where-you-work/", views.AffiliationsStep.as_view(), name="welcome-affiliations"),
    path("welcome/accounts/", views.AccountsStep.as_view(), name="welcome-accounts"),
    path("welcome/about-you/", views.AboutStep.as_view(), name="welcome-about"),
    path("welcome/check/", views.CheckStep.as_view(), name="welcome-check"),
    path("welcome/done/", views.DoneStep.as_view(), name="welcome-done"),
    path("organizations/find/", views.OrganizationSearch.as_view(), name="org-search"),
    path("account-center/identity/", views.IdentityView.as_view(), name="identity"),
    path("manage/organizations/", views.ManageOrganizations.as_view(), name="org-manage"),
    path("manage/organizations/from-ror/", views.ManageFromRor.as_view(), name="org-from-ror"),
    path("manage/organizations/new/", views.NewOrganization.as_view(), name="org-new"),
    path("manage/organizations/<str:uuid>/", views.TakeControl.as_view(), name="org-take-control"),
    path("manage/organizations/<str:uuid>/people/", views.OrganizationManagers.as_view(), name="org-managers"),
    path("review/requests/", views.ReviewRequests.as_view(), name="review"),
]
