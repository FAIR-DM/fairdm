"""The code the sample types guide shows."""

from sediments.models import SedimentSample

from fairdm.core.sample.models import Sample


def every_sample():
    """Every sample in the portal, each one as its own type."""
    return Sample.all_objects.all()


def sediment_samples():
    """Only the sediment samples."""
    return SedimentSample.all_objects.all()
