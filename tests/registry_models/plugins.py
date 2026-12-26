"""Plugins registered against models no URL configuration mounts."""

from django.views.generic import TemplateView

from fairdm import plugins
from fairdm.contrib.plugins import Plugin
from tests.registry_models.models import ConcreteSample, Station


@plugins.register(Station, label="Readings")
class StationReadings(Plugin, TemplateView):
    """A page beneath every station."""

    template_name = "base.html"


@plugins.register(ConcreteSample)
class ConcreteSampleNotes(Plugin, TemplateView):
    """A page registered against a type that is served beneath Sample."""

    template_name = "base.html"


@plugins.register(Station, menu=False)
class StationStaffOnly(Plugin, TemplateView):
    """A page beneath every station that nobody opens."""

    template_name = "base.html"
    check = False
