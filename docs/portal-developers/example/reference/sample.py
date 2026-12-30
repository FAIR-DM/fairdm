"""The examples of the Sample reference page, each with the imports it needs.

A comment naming the entry opens each example, so the page can show one whole.
"""

# ruff: noqa: E402, F811

# Fields

from django.contrib.gis.geos import Point
from sediments.models import SedimentSample


def create_sample(dataset):
    sample = SedimentSample.objects.create(
        name="C-14, 0.30 m",
        dataset=dataset,
        local_id="C-14/030",
        core_number="C-14",
        depth=0.3,
        location=Point(8.4115, 49.0094, srid=4326),
    )
    # sample.uuid is a short identifier beginning with "s".
    # Sample.all_objects.filter(dataset=dataset) holds every sample of the dataset,
    # each as its own type. dataset.samples.all() holds the released ones only.
    return sample


# Status

from fairdm.core.vocabularies import SAMPLE_STATUS


def mark_stored(sample):
    sample.status_id = f"{SAMPLE_STATUS}/stored"
    sample.save()
    return sample.get_status_label()  # "Stored"


# Class attributes

from sediments.models import SedimentSample


def sample_description_types():
    # "https://w3id.org/fairdm/vocabularies/description-types/sample"
    return SedimentSample.DESCRIPTION_TYPES


# Descriptions, dates and identifiers

from fairdm.core.sample.models import SampleDescription
from fairdm.core.vocabularies import DESCRIPTION_TYPES


def describe_collection(sample):
    description = SampleDescription(
        related=sample,
        type_id=f"{DESCRIPTION_TYPES}/sample-collection",
        value="Cut from the core with a wire saw.",
    )
    description.full_clean()
    description.save()
    return sample.descriptions.count()  # 1


# SampleRelation

from fairdm.core.sample.models import SampleRelation


def record_slice(core, slice_):
    return SampleRelation.objects.create(source=slice_, target=core, type="child_of")


# Sample.get_all_relationships()


def links_of(core):
    return core.get_all_relationships()  # the link to each slice cut from the core


# Sample.get_related_samples()


def slices_of(core):
    return core.get_related_samples(relationship_type="child_of")


# Sample.get_children()


def children_of(core):
    return core.get_children()  # the slices cut from the core


# Sample.get_parents()


def parents_of(slice_):
    return slice_.get_parents()  # the core the slice was cut from


# Sample.get_descendants()


def direct_children_of(core):
    return core.get_descendants(depth=1)  # the slices, as direct children only


# Sample.get_ancestors()


def ancestors_of(slice_):
    return slice_.get_ancestors()  # the core, and any sample it came from


# Sample.get_absolute_url()


def overview_address(sample):
    return sample.get_absolute_url()  # the address of the sample's overview page


# SampleQuerySet.with_related()

from sediments.models import SedimentSample


def samples_with_credits():
    return SedimentSample.objects.with_related()


# SampleQuerySet.with_metadata()

from sediments.models import SedimentSample


def samples_with_metadata():
    return SedimentSample.objects.with_metadata()


# SampleQuerySet.with_keywords()

from sediments.models import SedimentSample


def samples_with_keywords():
    return SedimentSample.objects.with_keywords()


# SampleQuerySet.by_relationship()

from sediments.models import SedimentSample


def slices_cut_from(core):
    return SedimentSample.objects.by_relationship(related_to=core)


# SampleQuerySet.get_descendants()

from sediments.models import SedimentSample


def everything_cut_from(core):
    return SedimentSample.objects.get_descendants(core, max_depth=2)


# SampleQuerySet.get_ancestors()

from sediments.models import SedimentSample


def everything_above(slice_):
    return SedimentSample.objects.get_ancestors(slice_)


# SampleQuerySet.inside()

from sediments.models import SedimentSample


def samples_around_karlsruhe():
    # (west, south, east, north), in degrees
    return SedimentSample.objects.inside((8.3, 48.9, 8.5, 49.1))


# SampleQuerySet.within_distance()

from django.contrib.gis.geos import Point
from sediments.models import SedimentSample


def samples_near_the_lab():
    lab = Point(8.4037, 49.0069, srid=4326)
    return SedimentSample.objects.within_distance(lab, 5_000)  # metres


# SampleQuerySet.nearest()

from django.contrib.gis.geos import Point
from sediments.models import SedimentSample


def samples_by_distance():
    lab = Point(8.4037, 49.0069, srid=4326)
    return SedimentSample.objects.nearest(lab)  # each carries .distance


# SampleQuerySet.published()

from sediments.models import SedimentSample


def published_samples():
    return SedimentSample.objects.published()


# SampleQuerySet.released()

from sediments.models import SedimentSample


def listed_samples():
    return SedimentSample.all_objects.released()


# SampleQuerySet.with_open_parents()

from sediments.models import SedimentSample


def samples_with_open_parents(user):
    return SedimentSample.all_objects.with_open_parents(
        user
    )  # each carries .dataset_open


# SampleQuerySet.visible_to()

from sediments.models import SedimentSample


def samples_for(user):
    return SedimentSample.all_objects.visible_to(user).with_related()


# SampleQuerySet.with_level()

from sediments.models import SedimentSample

from fairdm.contributors.choices import ContributionLevel


def samples_user_edits(user):
    return SedimentSample.all_objects.with_level(user, ContributionLevel.EDIT)


# SampleQuerySet.accessible_to()

from sediments.models import SedimentSample

from fairdm.contributors.choices import ContributionLevel


def samples_user_may_edit(user):
    return SedimentSample.all_objects.accessible_to(user, ContributionLevel.EDIT)


# SampleQuerySet.instance_of()

from sediments.models import SedimentSample

from fairdm.core.sample.models import Sample


def sediment_samples_among_all():
    return Sample.objects.instance_of(SedimentSample)


# SampleQuerySet.not_instance_of()

from sediments.models import SedimentSample

from fairdm.core.sample.models import Sample


def other_samples_among_all():
    return Sample.objects.not_instance_of(SedimentSample)
