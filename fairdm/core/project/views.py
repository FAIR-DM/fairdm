"""Views for creating and listing projects."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from fairdm.views import FairDMCreateView, FairDMListView
from fairdm.views.mixins import CreatedByUserMixin, RecordCardListMixin

from ..models import Project
from .filters import ProjectFilter
from .forms import ProjectCreateForm
from .models import ProjectQuerySet


class ProjectListView(RecordCardListMixin, FairDMListView):
    """List the public projects as cards, with filtering and sorting."""

    model = Project
    filterset_class = ProjectFilter
    list_item_template = "project/project_card.html"
    page_lead = _(
        "See what everyone in the portal is working on. Each project gathers the "
        "datasets collected for one piece of research, and the people behind it."
    )
    show_list_action = True

    def show_create_action(self, user):
        """Offer the create link only to a signed-in user."""
        return user.is_authenticated

    def get_queryset(self) -> QuerySet[Project]:
        """Limit to public projects and load everything a card draws, in a constant number of queries."""
        qs: ProjectQuerySet = super().get_queryset()
        return qs.get_visible().with_list_data().with_contributors()


class ProjectCreateView(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
    """Create a project and list the creating user at the manage level."""

    model = Project
    form_class = ProjectCreateForm
    page_title = _("Create a project")

    def get_success_url(self) -> str:
        """Redirect to the new project's own page."""
        return str(self.object.get_absolute_url())
