"""Sends a signed-in person to the first step until the portal knows their name.

Everything after the name can wait: the person may choose to finish later and use the portal.
"""

from django.shortcuts import redirect

ALLOWED_PREFIXES = (
    "/welcome/",
    "/invitation/",
    "/organizations/find/",
    # allauth's own pages: confirming an email, linking ORCID, adding emails, signing out.
    "/account-center/",
    "/static/",
    "/media/",
    "/__reload__/",
    "/hijack/",
    "/legal/",
    "/i18n/",
    "/jsi18n/",
    "/admin/",
)


class OnboardingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if (
            user is not None
            and user.is_authenticated
            and not user.is_superuser
            and request.method == "GET"
            and not request.path.startswith(ALLOWED_PREFIXES)
            and not request.headers.get("HX-Request")
        ):
            ob = getattr(user, "onboarding", None) if hasattr(user, "onboarding") else None
            if ob is not None and not ob.completed and not ob.required_done:
                return redirect("onboarding:welcome")
        return self.get_response(request)
