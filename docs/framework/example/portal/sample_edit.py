from sediments.forms import SedimentSampleForm

from fairdm.views import FairDMUpdateView


class SampleEdit(FairDMUpdateView):
    form_class = SedimentSampleForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs
