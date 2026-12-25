from django.db.models.signals import post_save
from django.dispatch import receiver

from fairdm.contrib.contributors.models import ClaimingAuditLog

from .models import Loan


@receiver(post_save, sender=ClaimingAuditLog)
def keep_the_loans_of_a_merged_profile(sender, instance, created, **kwargs):
    """Hand a merged profile's loans to the person who keeps the account.

    FairDM writes the merge's log entry before it deletes the profile, in the same
    transaction, so the loans move before the delete would remove them.
    """
    details = instance.details
    if created and instance.success and "discarded_pk" in details:
        Loan.objects.filter(borrower_id=details["discarded_pk"]).update(
            borrower_id=details["kept_pk"]
        )
