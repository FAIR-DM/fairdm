"""Reaching every dataset, and relating a section to the core it was cut from."""


def public_and_every_dataset():
    """Count the public datasets, then every dataset."""
    from fairdm.core.dataset.models import Dataset

    public = Dataset.objects.all()  # public datasets only
    every = Dataset.all_objects.all()  # every dataset
    return public, every


def relate(section, core):
    """Record that a section was cut from a core."""
    from fairdm.core.sample.models import SampleRelation

    return SampleRelation.objects.create(source=section, target=core, type="child_of")
