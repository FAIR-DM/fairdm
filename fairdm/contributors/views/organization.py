"""Views for listing organisations."""

from crispy_forms.layout import Layout
from django.utils.translation import gettext_lazy as _
from mvp_forms.layout import ToolbarDropdown

from fairdm.views import FairDMListView

from ..filters import OrganizationFilter
from ..models import Organization


class OrganizationListView(FairDMListView):
    """List organisations."""

    model = Organization
    filterset_class = OrganizationFilter
    title = _("Organizations")
    list_item_template = "contributors/contributor_card.html"
    grid = {"md": 2, "xl": 3}
    filter_layout = Layout(ToolbarDropdown("city"), ToolbarDropdown("country"))
