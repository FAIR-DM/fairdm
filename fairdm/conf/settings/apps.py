"""Application stack settings: INSTALLED_APPS, MIDDLEWARE, TEMPLATES and core Django settings.

Owns INSTALLED_APPS, MIDDLEWARE, TEMPLATES and core Django settings such as ROOT_URLCONF,
SITE_ID and TIME_ZONE. A portal's ``apps=[...]`` are registered ahead of FairDM's own apps
and the third-party set, so its templates and static files win at the same path. They stay
behind the Django contrib apps, which must load first. A portal adds its own middleware and
template context processors after ``setup()`` returns.
"""

import socket

from fairdm.conf.environment import env

BASE_DIR = globals()["BASE_DIR"]

# Order matters: the admin apps must come early.
INSTALLED_APPS = [
    "adminactions",
    "fairdm.contrib.admin.apps.FairDMAdminConfig",
    "fairdm.contrib.admin.apps.FairDMAdminSite",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.sites",
    "django.contrib.sitemaps",
    "django.contrib.staticfiles",
    "django.contrib.messages",
    "django.contrib.humanize",
    "django.contrib.gis",
    # The location fields are indexed with GistIndex, which needs this app (postgres.E005).
    "django.contrib.postgres",
    "django_cleanup.apps.CleanupConfig",
    # Ahead of a portal's apps so the shipped metadata formats register before any
    # format a portal adds and stay first in their family. It ships no templates.
    "fairdm.contrib.formats",
    # Ahead of FairDM's own apps so a portal's template or static file at the same path wins.
    *globals().get("FAIRDM_APPS", []),
    "fairdm",
    "fairdm.contrib.plugins",
    "fairdm.core.project",
    "fairdm.core.dataset",
    "fairdm.core.sample",
    "fairdm.core.measurement",
    "fairdm.contrib.activity",
    "fairdm.contrib.autocomplete",
    "fairdm.contrib.collections",
    "fairdm.contrib.contributors",
    "fairdm.contrib.import_export",
    "fairdm.contrib.location",
    "fairdm.contrib.identity",
    "fairdm.contrib.onboarding",
    # Ahead of allauth and mvp: it replaces templates both of them ship, and Django takes
    # the first one it finds.
    "mvp_accounts",
    # After fairdm.contrib.activity and mvp_accounts: FairDM's activity row and the
    # Account Center page win over the ones this package ships.
    "mvp_community",
    "actstream",
    # Above mvp: the table page django-mvp used to ship.
    "mvp_tables",
    "mvp",
    # Stores each person's preferences, which django-mvp's preferences page edits.
    "object_preferences",
    # Directly below mvp, which replaces some of its templates.
    "daisy_cotton",
    # Below daisy_cotton: stacks the header, body and footer parts of django-mvp's card, dialog
    # and sheet.
    "mvp_layout",
    "daisy_cotton_ext",
    "mvp_charts",
    "mvp_compliance",
    "polymorphic",
    "parler",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.orcid",
    "allauth.mfa",
    "allauth.usersessions",
    "dbbackup",
    "django_celery_beat",
    "fairdm.backups",
    "django_cotton",
    "django_tables2",
    "easy_icons",
    "easy_thumbnails",
    "flex_menu",
    "meta",
    "solo",
    "storages",
    "django_filters",
    "crispy_forms",
    "mvp_forms",
    # Below mvp_forms, whose django_tomselect/tomselect.html replaces this app's own.
    "django_tomselect",
    "literature.ui",
    "django_htmx",
    "literature",
    "licensing",
    "controlled_vocabularies",
    "ordered_model",
    "partial_dates",
    "taggit",
    "import_export",
    "waffle",
    "guardian",
    "django_countries",
    "hijack",
    "hijack.contrib.admin",
    "fairdm.api",
    "rest_framework",
    "knox",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "corsheaders",
]

# Order is critical: security and whitenoise must come early.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Reads request.user, so it follows the middleware that sets it. It stops nobody until a
    # portal publishes a document that has to be agreed to.
    "mvp_compliance.middleware.AgreementMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    # Below locale and authentication: it replaces the language LocaleMiddleware chose
    # with the one a signed-in person picked, and applies their timezone.
    "mvp.middleware.PreferencesMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sites.middleware.CurrentSiteMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    # Redirects before the view runs, so it follows authentication, messages and
    # allauth's account middleware, which it needs to have run.
    "fairdm.contrib.onboarding.middleware.OnboardingMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    # django-tomselect's model widgets read the current request through it.
    "django_tomselect.middleware.TomSelectMiddleware",
    "hijack.middleware.HijackUserMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "OPTIONS": {
            "context_processors": [
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.template.context_processors.media",
                "django.template.context_processors.csrf",
                "django.template.context_processors.tz",
                "django.template.context_processors.static",
                "fairdm.utils.context_processors.fairdm",
                "mvp.context_processors.mvp_config",
            ],
            "builtins": [
                "django.templatetags.i18n",
                "easy_icons.templatetags.easy_icons",
            ],
        },
    },
]

ROOT_URLCONF = env("DJANGO_ROOT_URLCONF")

# Set by portal projects.
WSGI_APPLICATION = None

SITE_ID = env("DJANGO_SITE_ID")
SITE_DOMAIN = env("DJANGO_SITE_DOMAIN")
SITE_NAME = META_SITE_NAME = env("DJANGO_SITE_NAME")

ADMIN_URL = f"{env('DJANGO_ADMIN_URL')}"
# Empty until an address is given, so server-error email goes nowhere rather than to a
# placeholder.
ADMINS = (
    [("Super User", env("DJANGO_SUPERUSER_EMAIL"))]
    if env("DJANGO_SUPERUSER_EMAIL")
    else []
)
MANAGERS = ADMINS

TIME_ZONE = env("DJANGO_TIME_ZONE", default="UTC")
USE_TZ = True
LANGUAGE_CODE = "en"
USE_I18N = True
USE_L10N = True

PARLER_DEFAULT_LANGUAGE_CODE = "en"
PARLER_LANGUAGES = {
    1: (
        {"code": "en"},
        {"code": "fr"},
        {"code": "de"},
    ),
    "default": {
        "fallback": "en",
        "hide_untranslated": False,
    },
}

FIXTURE_DIRS = (str(BASE_DIR / "fixtures"),)
LOCALE_PATHS = [str(BASE_DIR / "project" / "locale")]

# The gateway address of each local network, for the debug toolbar.
INTERNAL_IPS = [
    ".".join(ip.split(".")[:-1] + ["1"])
    for ip in socket.gethostbyname_ex(socket.gethostname())[2]
]

CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"

DJANGO_TABLES2_TEMPLATE = "django_tables2/bootstrap5-mvp.html"
