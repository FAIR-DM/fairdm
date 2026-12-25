"""The sample types guide's claims hold for the example's sediment sample.

Checks ``docs/portal-developers/guides/sample-types.md`` against ``sediments/models.py``,
``sediments/config.py``, the overview template and the example's
``guides/sample_types.py``.
"""

from pathlib import Path

import pytest
from django.core.exceptions import FieldError, ValidationError
from django.core.management import call_command
from django.template.loader import get_template
from guides.sample_types import every_sample, sediment_samples
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models

PAGE = (Path(__file__).resolve().parents[2] / "guides" / "sample-types.md").read_text(
    encoding="utf-8"
)


class TestRegisteringTheType:
    """The registry knows the type, as the shell command shows."""

    def test_the_shell_command_prints_true(self, capsys):
        call_command(
            "shell",
            command=(
                "from fairdm.registry import registry; "
                "print(registry.is_registered('sediments.sedimentsample'))"
            ),
        )

        # Django's shell may report models it could not import before the answer.
        assert capsys.readouterr().out.splitlines()[-1] == "True"
        assert "The command prints `True`." in PAGE


class TestWhatEverySampleHas:
    """A sediment sample inherits the fields every sample shares."""

    @pytest.mark.parametrize(
        "name",
        [
            "name",
            "image",
            "keywords",
            "tags",
            "dataset",
            "local_id",
            "status",
            "location",
            "location_elevation",
            "location_uncertainty",
        ],
    )
    def test_the_field_is_inherited(self, name):
        assert SedimentSample._meta.get_field(name).model is Sample
        assert f"`{name}`" in PAGE

    def test_a_type_cant_reuse_an_inherited_name(self):
        with pytest.raises(FieldError, match="name"):
            type(
                "ClashingSample",
                (Sample,),
                {
                    "__module__": "sediments.models",
                    "name": models.CharField(max_length=10),
                },
            )


class TestHowTypesAreStored:
    """Samples can be read at either level, at the cost the page gives."""

    @pytest.mark.django_db
    def test_every_sample_comes_back_as_its_own_type(self, django_assert_num_queries):
        sample = SedimentSampleFactory()

        with django_assert_num_queries(2):
            samples = list(every_sample())

        assert samples == [sample]
        assert type(samples[0]) is SedimentSample

    @pytest.mark.django_db
    def test_one_type_is_read_in_one_query(self, django_assert_num_queries):
        sample = SedimentSampleFactory()

        with django_assert_num_queries(1):
            assert list(sediment_samples()) == [sample]

    @pytest.mark.django_db
    @pytest.mark.parametrize("model", [Sample, Measurement])
    def test_the_base_models_cant_be_saved(self, model):
        with pytest.raises(ValidationError):
            model(name="Bare").save()

    def test_the_type_page_extends_the_shared_sample_page(self):
        template = get_template("sediments/sedimentsample_overview.html")

        source = Path(template.origin.name).read_text(encoding="utf-8")
        assert '{% extends "sample/sample_overview.html" %}' in source
        assert "`<app_label>/<model_name>_overview.html`" in PAGE
