"""Examples for the contribution levels and record access reference page."""


def compare_levels():
    """Compare two levels and read the label of one."""
    from fairdm.contributors.choices import ContributionLevel

    at_least = ContributionLevel.EDIT >= ContributionLevel.VIEW  # True
    label = ContributionLevel.MANAGE.label  # "Can manage"
    return at_least, label


def level_a_permission_needs():
    """Read the level that carries a permission."""
    from fairdm.contributors.access import REQUIRED_LEVEL

    return REQUIRED_LEVEL["change_dataset"].name  # "EDIT"


def ask_a_record(sample, user):
    """Ask what a user may do on a sample."""
    from fairdm.contributors.access import RecordAccess

    access = RecordAccess(sample)
    above = access.above  # [dataset, project]
    level = access.level_of(user)  # ContributionLevel.EDIT, or None
    needed = access.required_level("sample.change_sample")  # ContributionLevel.EDIT
    return above, level, needed, access.can_manage(user)


def ask_permissions(user, dataset, sample):
    """Ask Django's permission check about a dataset and a sample."""
    can_edit = user.has_perm("dataset.change_dataset", dataset)  # edit level or above
    can_delete = user.has_perm("sediments.delete_sedimentsample", sample)
    # manage level or above
    return can_edit, can_delete


def filter_by_level(user):
    """Filter datasets and samples by what a user may do with them."""
    from sediments.models import SedimentSample

    from fairdm.contributors.choices import ContributionLevel
    from fairdm.core.dataset.models import Dataset

    held = Dataset.all_objects.with_level(user, ContributionLevel.EDIT)
    offered = Dataset.all_objects.accessible_to(user, ContributionLevel.EDIT)
    visible = SedimentSample.all_objects.visible_to(user)
    return held, offered, visible


def core_form():
    """Build a form that leaves the dataset out for anyone who cannot manage it."""
    from django import forms
    from sediments.models import SedimentSample

    from fairdm.core.forms import ManagerOnlyFieldsMixin

    class CoreForm(ManagerOnlyFieldsMixin, forms.ModelForm):
        manager_only_fields = ("dataset",)

        class Meta:
            model = SedimentSample
            fields = ["name", "dataset"]

        def __init__(self, *args, request=None, **kwargs):
            super().__init__(*args, **kwargs)
            self.withhold_manager_only_fields(request)

    return CoreForm


def ask_who_may_see(user, sample):
    """Ask a sample whether a user may see it, and whether anyone may."""
    return sample.is_visible_to(user), sample.open_to_everyone
    # (True, False) for a team member on a sample in a dataset that is not published
