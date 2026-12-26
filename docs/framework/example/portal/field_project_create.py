from django.contrib.auth.mixins import LoginRequiredMixin

from fairdm.views import FairDMCreateView
from fairdm.views.mixins import CreatedByUserMixin


class FieldProjectCreateView(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
    pass
