"""Views for creating and listing projects."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.vocabularies import CONTACT_PERSON, CREATOR, PROJECT_MEMBER
from mvp.views import PageWidth

from fairdm.views import FairDMCreateView, FairDMListView

from ..models import Project
from .filters import ProjectFilter
from .forms import ProjectCreateForm
from .models import ProjectQuerySet


class ProjectListView(FairDMListView):
    """List the public projects as cards, with filtering and sorting."""

    model = Project
    filterset_class = ProjectFilter
    list_item_template = "project/project_card.html"
    grid = {"cols": 1, "gap": 4}
    toolbar_filters = ["q", "o"]
    # Laid out as the dataset list is: one step narrower than a list's default, and the filters in
    # a panel that slides in from the end at every width.
    page_width = PageWidth.MEDIUM
    filter_panel_attrs = {"position": "end", "breakpoint": False}
    page_class = "record-list"
    page_lead = _(
        "See what everyone in the portal is working on. Each project gathers the datasets collected "
        "for one piece of research, and the people behind it."
    )
    show_list_action = True

    def show_create_action(self, user):
        """Offer the create link only to a signed-in user."""
        return user.is_authenticated

    def get_queryset(self) -> QuerySet[Project]:
        """Limit to public projects and load everything a card draws, in a constant number of queries."""
        qs: ProjectQuerySet = super().get_queryset()
        return qs.get_visible().with_list_data().with_contributors()


class ProjectCreateView(LoginRequiredMixin, FairDMCreateView):
    """Create a project and list the creating user at the manage level."""

    model = Project
    form_class = ProjectCreateForm
    page_title = _("Create a project")

    def form_valid(self, form: ProjectCreateForm) -> HttpResponse:
        """Record the creator and list them at the manage level as Creator, ProjectMember and ContactPerson."""
        # `created_by` is editable=False, so it is set from the request user, never the form.
        form.instance.created_by = self.request.user
        response: HttpResponse = super().form_valid(form)

        Crediting(self.object).make_creator(
            self.request.user, roles=[CREATOR, PROJECT_MEMBER, CONTACT_PERSON]
        )

        return response

    def get_success_url(self) -> str:
        """Redirect to the new project's own page."""
        return str(self.object.get_absolute_url())
