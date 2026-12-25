from django.utils.translation import gettext_lazy as _
from loans.forms import BorrowForm
from sediments.models import SedimentSample

from fairdm.contrib.autocomplete.fields import SampleChoiceField


class BorrowCoreForm(BorrowForm):
    """The form for a portal that lends its sediment cores and nothing else."""

    sample = SampleChoiceField(
        type=SedimentSample, depends_on="dataset", label=_("Core")
    )
