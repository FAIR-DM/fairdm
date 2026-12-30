"""Examples for the Dataset reference page."""


def create_dataset():
    from fairdm.core.dataset.models import Dataset
    from fairdm.utils.choices import Visibility

    dataset = Dataset.objects.create(
        name="Grain size of Lake Brienz", visibility=Visibility.PUBLIC
    )
    return dataset, dataset.uuid.startswith("d"), dataset.published
    # (<Dataset: Grain size of Lake Brienz>, True, False)


def flags(dataset):
    return dataset.open_to_everyone, dataset.data_is_public
    # (True, False): the dataset is public and not yet published


def has_data(dataset):
    return dataset.has_data
    # False until a sample or measurement hangs beneath the dataset


def spatial_coverage(dataset):
    box = dataset.spatial_coverage(None)
    return box.west, box.south, box.east, box.north
    # (8.4115, 47.3769, 8.5417, 49.0094)


def managers(private):
    from fairdm.core.dataset.models import Dataset

    return (
        Dataset.objects.filter(pk=private.pk).exists(),
        Dataset.all_objects.filter(pk=private.pk).exists(),
    )
    # (False, True)


def visible_datasets():
    from fairdm.core.dataset.models import Dataset

    return Dataset.all_objects.visible_to(None).count()
    # 1


def literature_relation(dataset, item):
    from fairdm.core.dataset.models import DatasetLiteratureRelation

    relation = DatasetLiteratureRelation(
        dataset=dataset, literature_item=item, relationship_type="IsDocumentedBy"
    )
    return relation.get_relationship_type_display()
    # "Is Documented By"


def publish(dataset):
    from django.core.exceptions import ValidationError

    from fairdm.utils.choices import Visibility

    dataset.published = True
    dataset.save()
    # the dataset is public now
    dataset.visibility = Visibility.PRIVATE
    refused = dataset.makes_published_private()  # True
    try:
        dataset.clean()
    except ValidationError as error:
        return refused, error.message_dict["visibility"] == [
            dataset.published_stays_public_message()
        ]
    # (True, True)


def delete(dataset):
    from fairdm.core.dataset.models import PublishedDatasetProtect

    try:
        dataset.delete()
    except PublishedDatasetProtect as error:
        return str(error)
    # "A published dataset cannot be deleted: other people may cite it."
