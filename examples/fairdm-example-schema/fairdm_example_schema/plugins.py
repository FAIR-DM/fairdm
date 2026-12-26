from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.core.sample.models import Sample
from fairdm.plugins import Plugin, is_instance_of
from fairdm.views import FairDMTemplateView

from .models import DensityMeasurement, SnowSample


@plugins.register(Sample, label=_("Snow profile"), icon="chart", order=300)
class SnowProfile(Plugin, FairDMTemplateView):
    """Show where a snow sample was taken and how dense it is."""

    template_name = "fairdm_example_schema/snow_profile.html"
    page_title = _("Snow profile")
    check = staticmethod(is_instance_of(SnowSample))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["densities"] = DensityMeasurement.objects.filter(
            sample=self.base_object
        )
        return context
