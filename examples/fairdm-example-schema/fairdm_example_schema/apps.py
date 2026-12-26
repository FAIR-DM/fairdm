from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class ExampleSchemaConfig(AppConfig):
    name = "fairdm_example_schema"
    verbose_name = _("Snow schema")
