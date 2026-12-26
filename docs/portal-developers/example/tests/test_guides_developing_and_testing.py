"""The developing and testing guide's claims hold for the example and FairDM.

Checks ``docs/portal-developers/guides/developing-and-testing.md`` against the
development accounts FairDM creates, ``config/settings.py``'s factories,
``sediments/factories.py`` and the example's ``guides/developing_and_testing.py``.
"""

import ast
import re
from pathlib import Path
from unittest import mock

import pytest
from django.core.management import (
    CommandError,
    call_command,
    get_commands,
    load_command_class,
)
from django.utils.module_loading import import_string
from guides.developing_and_testing import project_with_metadata
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory

from fairdm.core.vocabularies import (
    ABSTRACT,
    DESCRIPTION_TYPES,
    SAMPLE_STATUS_UNKNOWN,
)
from fairdm.factories import MeasurementFactory, ProjectFactory, SampleFactory
from fairdm.management.commands.create_dev_accounts import (
    DEV_ACCOUNT_PASSWORD,
    DEV_ACCOUNTS,
)

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = (
    Path(__file__).resolve().parents[2] / "guides" / "developing-and-testing.md"
).read_text(encoding="utf-8")


def example_factories():
    """The `FAIRDM_FACTORIES` dictionary `config/settings.py` assigns."""
    tree = ast.parse((EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8"))
    (value,) = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and getattr(node.targets[0], "id", None) == "FAIRDM_FACTORIES"
    ]
    return ast.literal_eval(value)


def command_options(name):
    """The option strings a management command accepts."""
    command = load_command_class(get_commands()[name], name)
    parser = command.create_parser("manage.py", name)
    return {option for action in parser._actions for option in action.option_strings}


class TestSigningInAsEachRole:
    """The table of accounts is the one `create_dev_accounts` makes."""

    def test_the_table_lists_each_account_and_its_role(self):
        rows = dict(
            re.findall(r"^\| `([\w.]+@example\.com)` \| ([\w ]+) \|$", PAGE, re.M)
        )

        assert rows == {
            account["email"]: account["role"] or "None" for account in DEV_ACCOUNTS
        }

    def test_every_password_is_password(self):
        assert DEV_ACCOUNT_PASSWORD == "password"
        assert "Each account's password is `password`" in PAGE

    def test_the_command_refuses_outside_development(self):
        with (
            mock.patch(
                "fairdm.apps.FairDMConfig.resolved_environment",
                return_value="production",
            ),
            pytest.raises(CommandError, match="Refusing"),
        ):
            call_command("create_dev_accounts")


class TestRecordsToLookAt:
    """The example lists a factory for each of its types."""

    def test_each_factory_builds_the_model_it_is_listed_for(self):
        factories = example_factories()

        assert set(factories) == {
            "sediments.SedimentSample",
            "sediments.GrainSizeMeasurement",
        }
        for label, path in factories.items():
            assert import_string(path)._meta.model._meta.label == label

    def test_the_command_takes_the_options_the_page_uses(self):
        assert {"--projects", "--max-samples", "--clear"} <= command_options(
            "generate_fake_data"
        )


class TestAFactoryForEachType:
    """The base factories fill the shared fields, and the types' factories the rest."""

    def test_the_sample_factory_fills_the_shared_fields(self):
        assert {"name", "local_id", "dataset"} <= set(SampleFactory._meta.declarations)

    @pytest.mark.django_db
    def test_the_status_takes_its_default(self):
        assert SedimentSampleFactory().status_id == SAMPLE_STATUS_UNKNOWN

    def test_the_measurement_factory_gives_the_sample_no_default(self):
        assert "sample" not in MeasurementFactory._meta.declarations

    @pytest.mark.django_db
    def test_the_measurement_sample_is_in_the_measurement_dataset(self):
        measurement = GrainSizeMeasurementFactory()

        assert measurement.sample.dataset == measurement.dataset

    @pytest.mark.django_db
    def test_the_undated_trait_leaves_the_date_empty(self):
        assert SedimentSampleFactory(undated=True).collected_on is None
        assert "`SedimentSampleFactory(undated=True)`" in PAGE


class TestMetadataWhenAsked:
    """A factory makes descriptions and dates only when asked."""

    @pytest.mark.django_db
    def test_the_project_has_the_descriptions_and_date_it_asked_for(self):
        project = project_with_metadata()

        types = {description.type_id for description in project.descriptions.all()}
        assert types == {ABSTRACT, f"{DESCRIPTION_TYPES}/objectives"}
        assert project.dates.count() == 1

    @pytest.mark.django_db
    def test_a_plain_factory_makes_none(self):
        project = ProjectFactory()

        assert project.descriptions.count() == 0
        assert project.dates.count() == 0
        assert not project.image

    @pytest.mark.django_db
    def test_a_type_outside_the_vocabulary_raises_value_error(self):
        with pytest.raises(ValueError, match="objectives"):
            ProjectFactory(
                descriptions=1, descriptions__types=["https://example.org/no-type"]
            )
