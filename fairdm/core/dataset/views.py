"""Views for creating and listing datasets."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _
from mvp.views import PageWidth

from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.vocabularies import CONTACT_PERSON, CREATOR, PROJECT_MEMBER
from fairdm.views import FairDMCreateView, FairDMListView

from .filters import DatasetFilter
from .forms import DatasetCreateForm
from .models import Dataset, DatasetQuerySet


class DatasetCreateView(LoginRequiredMixin, FairDMCreateView):
    """Create a dataset, crediting the creating user as Creator, ProjectMember and ContactPerson."""

    model = Dataset
    form_class = DatasetCreateForm
    page_title = _("Create a Dataset")
    default_roles = [CREATOR, PROJECT_MEMBER, CONTACT_PERSON]

    def get_form_kwargs(self):
        """Pass the request to the form for user-specific filtering."""
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs

    def get_success_url(self) -> str:
        """Redirect to the new dataset's own page."""
        return str(self.object.get_absolute_url())

    def form_valid(self, form) -> HttpResponse:
        """Record the creator and list them at the manage level as Creator, ProjectMember and ContactPerson."""
        # `created_by` is editable=False, so it is set from the request user, never the form.
        form.instance.created_by = self.request.user
        response: HttpResponse = super().form_valid(form)

        Crediting(self.object).make_creator(
            self.request.user, roles=[CREATOR, PROJECT_MEMBER, CONTACT_PERSON]
        )

        return response


class DatasetListView(FairDMListView):
    """List the visible datasets as cards, with filtering and sorting."""

    model = Dataset
    filterset_class = DatasetFilter
    page_title = _("Datasets")
    page_icon = "dataset"
    list_item_template = "dataset/dataset_card.html"
    grid = {"cols": 1, "gap": 4}
    toolbar_filters = ["q", "o"]
    # One step narrower than a list's default, and the filters in a panel that slides in
    # from the end at every width rather than a column beside the list on a wide screen.
    page_width = PageWidth.MEDIUM
    filter_panel_attrs = {"position": "end", "breakpoint": False}
    page_class = "record-list"
    page_lead = _(
        "Browse the datasets published in the portal. "
        "Open one to see what was collected, how, and by whom."
    )

    def get_queryset(self) -> QuerySet[Dataset]:
        """Load everything a card draws, so the query count does not grow with the page."""
        qs: DatasetQuerySet = super().get_queryset()
        return qs.outside_private_projects().with_list_data()
