"""The address a person's or an organisation's plugins are served beneath."""

from fairdm.contributors.models import Contributor
from fairdm.plugins import registry

# A person or an organisation is addressed as `/contributor/<uuid>/`, in the singular.
registry.declare_addressing(
    Contributor, "<str:uuid>", {"uuid": "uuid"}, prefix="contributor"
)
