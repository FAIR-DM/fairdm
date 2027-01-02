"""Views for listing and adding people."""

from crispy_forms.layout import Layout
from django.db.models.base import Model as Model
from django.utils.translation import gettext_lazy as _
from mvp_forms.layout import ToolbarDropdown

from fairdm.views import FairDMListView

from ..filters import PersonFilter
from ..models import Person


class PersonListView(FairDMListView):
    """List people, excluding superusers and deactivated accounts.

    With no sort chosen, people are listed by name, and people of one name by primary
    key, as the name sort orders them.
    """

    model = Person
    page_title = _("People")
    page_icon = "people"
    filterset_class = PersonFilter
    queryset = Person.objects.real().active()
    ordering = ["name", "pk"]
    list_item_template = "contributors/contributor_card.html"
    grid = {"md": 2, "xl": 3}
    show_create_action = False
    filter_layout = Layout(
        ToolbarDropdown("city"),
        ToolbarDropdown("country"),
        ToolbarDropdown("affiliation"),
    )

    def get_queryset(self):
        """Prefetch what each person's card reads."""
        return super().get_queryset().for_cards()
