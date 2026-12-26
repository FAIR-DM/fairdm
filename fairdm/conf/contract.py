"""What an addon may rely on, and the scan that finds an addon relying on more.

``ADDON_CONTRACT`` is the one place the public modules and names are written. The
developer documentation includes it as it stands, and the start-up check reads it.
"""

import ast
import importlib.util
from dataclasses import dataclass
from pathlib import Path

# fmt: off
ADDON_CONTRACT: dict[str, tuple[str, ...]] = {
    "fairdm": ("register", "registry", "setup"),
    "fairdm.api.router": ("fairdm_api_router",),
    "fairdm.api.serializers": (
        "BaseMeasurementSerializer",
        "RecordListSerializer",
        "RecordReferenceField",
    ),
    "fairdm.api.viewsets": ("under_heading",),
    "fairdm.contrib.autocomplete.fields": (
        "DatasetChoiceField",
        "DatasetMultipleChoiceField",
        "SampleChoiceField",
        "SampleMultipleChoiceField",
    ),
    "fairdm.contrib.autocomplete.filters": ("RecordMultipleFilter",),
    "fairdm.contrib.collections.tables": ("MeasurementTable",),
    "fairdm.contrib.contributors.choices": ("ContributionLevel",),
    "fairdm.contrib.contributors.forms.profile": ("PersonProfileForm",),
    "fairdm.contrib.contributors.models": (
        "ClaimingAuditLog",
        "Contributor",
        "Organization",
        "Person",
    ),
    "fairdm.contrib.contributors.services.crediting": ("Crediting",),
    "fairdm.contrib.formats.registry": ("MetadataFormat", "formats"),
    "fairdm.contrib.plugins.access": ("can_open",),
    "fairdm.core.dataset.models": ("Dataset",),
    "fairdm.core.measurement.admin": ("MeasurementChildAdmin",),
    "fairdm.core.measurement.config": ("BaseMeasurementConfiguration",),
    "fairdm.core.measurement.filters": ("MeasurementFilterMixin",),
    "fairdm.core.measurement.forms": ("MeasurementFormMixin",),
    "fairdm.core.measurement.models": ("Measurement",),
    "fairdm.core.project.models": ("Project",),
    "fairdm.core.sample.config": ("BaseSampleConfiguration",),
    "fairdm.core.sample.forms": ("SampleFormMixin",),
    "fairdm.core.sample.models": ("Sample",),
    "fairdm.core.vocabularies": ("CONTRIBUTOR_ROLES",),
    "fairdm.db": ("models",),
    "fairdm.db.models": ("*",),
    "fairdm.factories": ("MeasurementFactory", "SampleFactory"),
    "fairdm.forms": ("Form", "ModelForm", "PartialDateField"),
    "fairdm.plugins": (
        "Plugin",
        "can_open",
        "has_perm",
        "holds_level",
        "is_instance_of",
        "record_is_visible",
        "register",
        "registry",
        "reverse",
        "slugify",
    ),
    "fairdm.portal_roles": ("PortalRole", "PortalRoles"),
    "fairdm.registry": (
        "Authority",
        "Citation",
        "MeasurementConfig",
        "ModelConfiguration",
        "ModelMetadata",
        "SampleConfig",
        "register",
        "registry",
    ),
    "fairdm.utils.choices": ("Visibility",),
    "fairdm.views": (
        "FairDMCreateView",
        "FairDMDeleteView",
        "FairDMDetailView",
        "FairDMListView",
        "FairDMTableView",
        "FairDMTemplateView",
        "FairDMUpdateView",
    ),
    "fairdm.views.mixins": ("RelatedObjectMixin",),
}
# fmt: on

SKIPPED_DIRECTORIES = {"migrations", "tests", "__pycache__"}
"""Directories the scan of an addon leaves out: generated code and test code."""


@dataclass(frozen=True)
class Breach:
    """One import of a FairDM name that is outside the contract.

    Attributes:
        module: The FairDM module the name is imported from.
        name: The name imported, or an empty string for a plain ``import module``.
        path: The addon's file that imports it.
        line: The line of the import.
    """

    module: str
    name: str
    path: Path
    line: int


class AddonContract:
    """The modules and names an addon may import, and the scan for imports outside them.

    Attributes:
        modules: Each public module, with the names it offers. ``"*"`` offers every name.
    """

    def __init__(self, modules: dict[str, tuple[str, ...]]):
        self.modules = modules

    def allows(self, module: str, name: str = "") -> bool:
        """Say whether an addon may import ``name`` from ``module``.

        Args:
            module: A dotted module name beginning ``fairdm``.
            name: The imported name, or an empty string for ``import module``.

        Returns:
            ``True`` when the module is listed and the name is one of its names, or the
            module lists every name. A submodule named in the contract is a name of its
            parent: ``from fairdm.api import router`` passes when ``fairdm.api.router``
            is listed.
        """
        if not name:
            return module in self.modules
        allowed = self.modules.get(module)
        if allowed is not None and (name in allowed or "*" in allowed):
            return True
        return f"{module}.{name}" in self.modules

    def breaches_in_source(self, source: str | bytes, path: Path) -> list[Breach]:
        """Return the imports in ``source`` that reach outside the contract.

        Args:
            source: The text of one Python file, or its bytes, which carry the file's
                own declaration of its encoding.
            path: Where the file is, kept on each breach.

        Returns:
            The breaches, in the order the file imports them. A file that cannot be
            parsed has none.
        """
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError):
            return []

        found: list[Breach] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.partition(".")[0] == "fairdm" and not self.allows(
                        alias.name
                    ):
                        found.append(Breach(alias.name, "", path, node.lineno))
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                if node.module.partition(".")[0] != "fairdm":
                    continue
                for alias in node.names:
                    if not self.allows(node.module, alias.name):
                        found.append(Breach(node.module, alias.name, path, node.lineno))
        return sorted(found, key=lambda breach: (str(breach.path), breach.line))

    def breaches_in_package(self, package: str) -> list[Breach]:
        """Return every import of a package's own code that reaches outside the contract.

        The package is found, not imported, and its migrations and tests are left out.

        Args:
            package: The importable name of an addon package.

        Returns:
            The breaches, or an empty list for a package that cannot be found.
        """
        try:
            spec = importlib.util.find_spec(package)
        except (ImportError, ValueError):
            return []
        if spec is None:
            return []

        if spec.submodule_search_locations:
            files = [
                file
                for root in spec.submodule_search_locations
                for file in sorted(Path(root).rglob("*.py"))
                if not SKIPPED_DIRECTORIES.intersection(file.relative_to(root).parts)
            ]
        elif spec.origin:
            files = [Path(spec.origin)]
        else:
            files = []

        found: list[Breach] = []
        for file in files:
            try:
                source = file.read_bytes()
            except OSError:
                continue
            found.extend(self.breaches_in_source(source, file))
        return found


addon_contract = AddonContract(ADDON_CONTRACT)
"""The contract the start-up check holds every addon to."""
