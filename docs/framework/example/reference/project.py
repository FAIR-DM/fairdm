"""Examples for the Project reference page."""


def create_project():
    from fairdm.core.project.models import Project
    from fairdm.utils.choices import Visibility

    project = Project.objects.create(name="Alpine lake sediments")
    return project, project.visibility == Visibility.PRIVATE, project.uuid[0]
    # (<Project: Alpine lake sediments>, True, "p")


def check_funding(funding):
    from django.core.exceptions import ValidationError

    from fairdm.core.project.validators import validate_funding

    try:
        validate_funding(funding)
    except ValidationError as error:
        return error.code
    return None
    # check_funding([{"funderName": "Swiss National Science Foundation"}]) is None
    # check_funding([{"funderName": "SNSF", "grant": "1"}]) is "funding_unknown_key"


def status_and_visibility(project):
    return project.is_active, project.open_to_everyone, project.status_badge_variant
    # (False, False, "neutral") for a new project


def spatial_coverage(project):
    box = project.spatial_coverage(None)
    return box.west, box.south, box.east, box.north
    # (8.4115, 47.3769, 8.5417, 49.0094)


def dataset_count(project):
    from fairdm.core.project.models import Project

    card = Project.objects.with_list_data().get(pk=project.pk)
    return card.dataset_count
    # 1, for one public dataset and one private one


def date_types():
    from fairdm.core.project.models import ProjectDate

    return [
        concept.uri.rsplit("/", 1)[-1] for concept in ProjectDate.get_type_concepts()
    ]
    # ["start", "end"]


def delete(project):
    from fairdm.core.project.models import PublicDatasetsProtect

    try:
        project.delete()
    except PublicDatasetsProtect as error:
        return str(error)
    # "Cannot delete project: 1 public dataset(s) must be made private or deleted first."
