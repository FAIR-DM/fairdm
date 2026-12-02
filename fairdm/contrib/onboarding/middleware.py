"""Keeps a signed-in account at the name step until it has saved one."""

from django.conf import settings
from django.shortcuts import redirect
from django.urls import Resolver404, resolve

from .models import Onboarding
from .steps import STEPS

NAME_URL = "onboarding:name"


class OnboardingMiddleware:
    """Redirect a page load by a held account to the name step.

    A page load is a GET that accepts HTML and carries no `HX-Request` header.
    The account is held when `Onboarding.objects.is_held` says so, and it gets
    its record the first time it is held. The pages a person with no name still
    needs are decided from the route the address resolves to, never from a list
    of address prefixes: the steps and the pages that belong to them, every page
    whose view comes from allauth,
    the legal pages, the administration site, the language switch, the
    javascript catalogue and the API. Static and media files are told apart by
    their configured prefixes.

    Add it to `MIDDLEWARE` after allauth's `AccountMiddleware`.
    """

    open_namespaces = frozenset({"mvp_compliance", "admin", "api", "hijack"})
    open_onboarding_names = frozenset(
        {step.url_name.partition(":")[2] for step in STEPS}
        | {"index", "later", "invitation", "invitation-answered", "identity"}
    )
    open_url_names = frozenset({"set_language", "javascript-catalog"})
    open_url_name_prefixes = ("account_", "socialaccount_")

    def __init__(self, get_response):
        """Keep the next handler in the chain.

        Args:
            get_response: The next middleware or the view.
        """
        self.get_response = get_response

    def __call__(self, request):
        """Redirect a held account's page load, and pass everything else on.

        Args:
            request: The incoming request.

        Returns:
            A redirect to the name step, or the response of the next handler.
        """
        if self.is_page_load(request) and self.is_held(request):
            return redirect(NAME_URL)
        return self.get_response(request)

    def is_page_load(self, request):
        """Say whether a request is a person opening a page in a browser.

        Args:
            request: The incoming request.

        Returns:
            True for a GET that accepts HTML and is not an htmx request.
        """
        return (
            request.method == "GET"
            and "text/html" in request.headers.get("Accept", "")
            and "HX-Request" not in request.headers
        )

    def is_held(self, request):
        """Say whether this request's account must go to the name step.

        Starts the account's record when it is held, so a held account has one.

        Args:
            request: The incoming request.

        Returns:
            True when the account is held and the address is not an exception.
        """
        user = getattr(request, "user", None)
        if user is None or not Onboarding.objects.is_held(user):
            return False
        if self.is_open(request):
            return False
        Onboarding.objects.start(user)
        return True

    def is_open(self, request):
        """Say whether an address is one a held account may open.

        Args:
            request: The incoming request.

        Returns:
            True for the exceptions, and for an address that resolves to nothing.
        """
        if request.path.startswith((settings.STATIC_URL, settings.MEDIA_URL)):
            return True
        try:
            match = resolve(request.path_info)
        except Resolver404:
            return True
        return (
            match.func.__module__.startswith("allauth.")
            or bool(self.open_namespaces.intersection(match.namespaces))
            or (
                "onboarding" in match.namespaces
                and match.url_name in self.open_onboarding_names
            )
            or match.url_name in self.open_url_names
            or str(match.url_name).startswith(self.open_url_name_prefixes)
        )
