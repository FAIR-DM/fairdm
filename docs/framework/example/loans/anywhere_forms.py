from django.utils.translation import gettext_lazy as _

from fairdm.contrib.autocomplete.fields import SampleChoiceField

from .forms import BorrowForm


class BorrowAnywhereForm(BorrowForm):
    """Offer the chosen dataset's samples first, and still accept any sample the person may see."""

    sample = SampleChoiceField(prefer="dataset", label=_("Sample"))
