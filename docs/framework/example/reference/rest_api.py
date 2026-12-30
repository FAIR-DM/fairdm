"""Short examples for the REST API reference page."""


def record_address():
    """The address of one sediment sample in the API."""
    from django.urls import reverse

    return reverse(
        "api:samples-sediment-samples-detail",
        kwargs={"uuid": "smgvQVKcvohr7ManTzLJL8J"},
    )


def who_may_see(request, view, sample):
    """Ask whether the caller may read a sample; count the samples anyone may read."""
    from sediments.models import SedimentSample

    from fairdm.api.filters import get_public_filter
    from fairdm.api.permissions import FairDMObjectPermissions

    allowed = FairDMObjectPermissions().can_see(request, view, sample)
    anyone = SedimentSample.all_objects.filter(get_public_filter(SedimentSample))
    return allowed, anyone.count()
    # (True, 1) for a sample in a public, published dataset


def refuse_private(dataset):
    """Check a request that makes a published dataset private."""
    from fairdm.api.serializers import DatasetSerializer
    from fairdm.utils.choices import Visibility

    serializer = DatasetSerializer(
        dataset, data={"visibility": Visibility.PRIVATE}, partial=True
    )
    serializer.is_valid()
    return serializer.errors["visibility"]
    # ["A published dataset stays public: other people may cite it. Only a granted
    # takedown request can withdraw it."]
