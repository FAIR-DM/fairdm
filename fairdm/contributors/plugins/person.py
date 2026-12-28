"""Plugins for contributor pages: the projects and datasets a contributor is credited on."""

from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.core.dataset.views import DatasetListView
from fairdm.core.project.views import ProjectListView
from fairdm.plugins import Plugin

from ..models import Contributor, Organization


@plugins.register(Contributor, label=_("Projects"), icon="project", order=100)
class ContributorProjects(Plugin, ProjectListView):  # type: ignore[misc]
    """List the projects a contributor is credited on."""

    page_title = _("Projects")

    def get_queryset(self, *args, **kwargs):
        """Limit to this contributor's projects."""
        return (
            self.base_object.get_public_projects().with_list_data().with_contributors()
        )

    def get_page_title(self):
        """Title the page "My Projects" on the user's own profile."""
        if self.request.user == self.base_object:
            return _("My Projects")
        return super().get_page_title()

    def get_page_lead(self):
        """Say whose projects these are, to a visitor or to the person themselves."""
        if self.request.user == self.base_object:
            return gettext(
                "The public projects you're credited on, "
                "as others see them on your profile."
            )
        if isinstance(self.base_object, Organization):
            return gettext("Public projects that %(name)s has contributed to.") % {
                "name": self.base_object
            }
        return gettext("Public projects %(name)s has worked on.") % {
            "name": self.base_object
        }


@plugins.register(Contributor, label=_("Datasets"), icon="dataset", order=200)
class ContributorDatasets(Plugin, DatasetListView):  # type: ignore[misc]
    """List the datasets a contributor is credited on."""

    page_title = _("Datasets")

    def get_queryset(self, *args, **kwargs):
        """Limit to this contributor's datasets."""
        return self.base_object.get_public_datasets().with_list_data()

    def get_page_title(self):
        """Title the page "My Datasets" on the user's own profile."""
        if self.request.user == self.base_object:
            return _("My Datasets")
        return super().get_page_title()

    def get_page_lead(self):
        """Say whose datasets these are, to a visitor or to the person themselves."""
        if self.request.user == self.base_object:
            return gettext(
                "The public datasets you're credited on, "
                "as others see them on your profile."
            )
        if isinstance(self.base_object, Organization):
            return gettext("Public datasets that %(name)s has contributed to.") % {
                "name": self.base_object
            }
        return gettext("Public datasets %(name)s helped create.") % {
            "name": self.base_object
        }
