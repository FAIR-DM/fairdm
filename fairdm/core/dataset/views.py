"""Views for creating and listing datasets."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from fairdm.views import FairDMCreateView, FairDMListView
from fairdm.views.mixins import CreatedByUserMixin, RecordCardListMixin

from .filters import DatasetFilter
from .forms import DatasetCreateForm
from .models import Dataset, DatasetQuerySet


class DatasetCreateView(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
    """Create a dataset, crediting the creating user as Creator, ProjectMember and ContactPerson."""

    model = Dataset
    form_class = DatasetCreateForm
    page_title = _("Create a Dataset")

    def get_form_kwargs(self):
        """Pass the request to the form for user-specific filtering."""
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs

    def get_success_url(self) -> str:
        """Redirect to the new dataset's own page."""
        return str(self.object.get_absolute_url())


class DatasetListView(RecordCardListMixin, FairDMListView):
    """List the visible datasets as cards, with filtering and sorting."""

    model = Dataset
    filterset_class = DatasetFilter
    page_title = _("Datasets")
    page_icon = "dataset"
    list_item_template = "dataset/dataset_card.html"
    page_lead = _(
        "Browse every dataset in the portal that you can see. "
        "Open one to see what was collected, how, and by whom."
    )

    def get_queryset(self) -> QuerySet[Dataset]:
        """Load everything a card draws, so the query count does not grow with the page."""
        qs: DatasetQuerySet = super().get_queryset()
        return qs.outside_private_projects().with_list_data()
