"""The Your identity entry in the Account Center."""

from django.utils.translation import gettext_lazy as _
from mvp.menus import AccountCenterMenu, MenuGroup
from mvp_accounts.menus import AccountEntry

AccountCenterMenu.append(
    MenuGroup(
        name="identity",
        extra_context={"label": _("Identity")},
        children=[
            AccountEntry(
                name="your-identity",
                view_name="onboarding:identity",
                extra_context={"label": _("Your identity"), "icon": "link"},
            ),
        ],
    )
)
