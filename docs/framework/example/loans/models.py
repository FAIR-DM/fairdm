from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from fairdm.core.sample.models import Sample


class Loan(models.Model):
    """A request to borrow a physical sample, and what the sample's team decided."""

    class Status(models.TextChoices):
        REQUESTED = "requested", _("Requested")
        APPROVED = "approved", _("Approved")
        DECLINED = "declined", _("Declined")
        RETURNED = "returned", _("Returned")

    sample = models.ForeignKey(
        Sample,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name=_("sample"),
        help_text=_("The sample asked for."),
    )
    borrower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name=_("borrower"),
        help_text=_("The person who asked to borrow the sample."),
    )
    purpose = models.TextField(
        verbose_name=_("purpose"),
        help_text=_("What the borrower will do with the sample."),
    )
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.REQUESTED,
        verbose_name=_("status"),
        help_text=_("Where the request stands."),
    )
    requested = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("requested"),
        help_text=_("When the request was made."),
    )

    class Meta:
        ordering = ["-requested"]
        verbose_name = _("loan")
        verbose_name_plural = _("loans")

    def __str__(self):
        return f"{self.sample} for {self.borrower}"
