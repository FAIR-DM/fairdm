"""Root URL configuration for a FairDM portal."""

from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path, re_path
from django.views import defaults as default_views
from django.views.generic import RedirectView
from django.views.i18n import JavaScriptCatalog
from mvp.views.account import AccountCenterView

from fairdm.contrib.contributors.views.orcid import orcid_callback, orcid_login
from fairdm.views.generic import FairDMHomeView
from fairdm.views.permalink import PORTAL_ID_PATTERN, PermalinkView

from .setup import addon_urls

urlpatterns = [
    path("", include("fairdm.contrib.admin.urls")),
    path(r"jsi18n/", JavaScriptCatalog.as_view(), name="javascript-catalog"),
    path("literature/", include("literature.ui.urls")),
    path("search/", include("mvp.search.urls")),
    # The search behind every concept field's form control.
    path("vocabularies/", include("controlled_vocabularies.urls")),
    path("", FairDMHomeView.as_view(), name="home"),
    path("", include("fairdm.contrib.onboarding.urls")),
    path("", include("fairdm.core.urls")),
    path("", include("fairdm.contrib.collections.urls")),
    path("", include("fairdm.contrib.contributors.urls")),
    path("", include("fairdm.contrib.import_export.urls")),
    path("api/", include(("fairdm.api.urls", "api"), namespace="api")),
    path("account/tokens/", include("mvp_accounts.tokens.urls")),
    path("account-center/", include("mvp.urls")),
    # Ahead of allauth's own routes for these addresses, which fail with a server error
    # while no ORCID application is configured.
    # The prototype's join pages take the place of allauth's sign-up form.
    path("account-center/signup/", RedirectView.as_view(url="/join/", query_string=True)),
    path("account-center/orcid/login/", orcid_login),
    path("account-center/orcid/login/callback/", orcid_callback),
    path("account-center/", include("allauth.urls")),
    # django-mvp mounts its landing page at ``account/`` inside ``mvp.urls``. Django reverses a
    # name to the last pattern that carries it, so this route, which keeps FairDM's address for
    # the same view, has to come after the include.
    path("account-center/", AccountCenterView.as_view(), name="account-center"),
    path("legal/", include("mvp_compliance.urls")),
    path("autocomplete/", include("fairdm.contrib.autocomplete.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
    path("hijack/", include("hijack.urls")),
]

if addon_urls:
    for addon_url in addon_urls:
        urlpatterns += [
            path("", include(addon_url)),
        ]

# Last, so that every page the portal or an addon declares wins over a permanent link.
urlpatterns += [
    re_path(
        rf"^(?P<portal_id>{PORTAL_ID_PATTERN})/$",
        PermalinkView.as_view(),
        name="permalink",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    urlpatterns += [
        path(
            "400/",
            default_views.bad_request,
            kwargs={"exception": Exception("Bad Request!")},
        ),
        path(
            "403/",
            default_views.permission_denied,
            kwargs={"exception": Exception("Permission Denied")},
        ),
        path(
            "404/",
            default_views.page_not_found,
            kwargs={"exception": Exception("Page not Found")},
        ),
        path(
            "500/",
            default_views.server_error,
        ),
    ]

    if "django_browser_reload" in settings.INSTALLED_APPS:
        urlpatterns += [
            path("__reload__/", include("django_browser_reload.urls")),
        ]
