"""Addon discovery and configuration loading.

Handles integration of FairDM addons that provide additional settings, apps, and middleware.
"""

import importlib
import importlib.util
import logging
import os
from importlib import import_module
from importlib.metadata import entry_points

from django.core.exceptions import ImproperlyConfigured

logger = logging.getLogger(__name__)

DISCOVER_SCHEMAS_VARIABLE = "FAIRDM_DISCOVER_SCHEMAS"
"""The environment variable that switches discovery of installed schema packages off."""

SCHEMA_ENTRY_POINT_GROUP = "fairdm.schemas"
"""The entry point group an installed schema package joins to be found at start-up."""

addon_urls: list[str] = []

loaded_addons: list[str] = []
"""The packages the last call to ``load_addons`` set out to load, in load order."""


def discover_schema_packages() -> list[str]:
    """Find the installed packages that declare themselves a schema package.

    A package declares itself by an entry point in the ``fairdm.schemas`` group whose
    value is the name of its addon package, such as ``fairdm_example_schema``. Only the
    declaration is read: no package is imported here.

    Returns:
        The package names, in the order of the entry points' names, each once.
    """
    found = sorted(
        entry_points(group=SCHEMA_ENTRY_POINT_GROUP), key=lambda point: point.name
    )
    names: list[str] = []
    for point in found:
        package = point.value.partition(":")[0].strip()
        if package and package not in names:
            names.append(package)
            dist = getattr(point, "dist", None)
            origin = f"{dist.name} {dist.version}" if dist else "an installed package"
            logger.info(f"✓ Found schema package '{package}' from {origin}")
    return names


def get_module_path(module_name: str) -> str:
    """Get the file system path to a Python module.

    Args:
        module_name: Fully qualified module name (e.g., 'myapp.conf').

    Returns:
        Absolute path to the module file.

    Raises:
        ModuleNotFoundError: The module cannot be found.
        ValueError: The module is a package, not a single file.
    """
    spec = importlib.util.find_spec(module_name)
    if spec is None or spec.origin is None:
        raise ModuleNotFoundError(f"Module '{module_name}' not found")

    if spec.submodule_search_locations:
        raise ValueError(f"'{module_name}' is a package, not a module")

    return os.path.abspath(spec.origin)


def discover_addon_setup_modules(
    addons: list[str], env_profile: str
) -> list[tuple[str, str]]:
    """Discover setup modules for the given addon packages.

    Args:
        addons: List of addon package names.
        env_profile: Environment profile, used for validation.

    Returns:
        ``(addon_name, absolute path to its setup module file)`` pairs, one per addon
        whose setup module was found and passed validation. The name travels with its
        path so a later failure applying that file can still name the addon.

    Raises:
        ImproperlyConfigured: On the production baseline, an addon cannot be imported,
            has no ``__fdm_setup_module__``, has a setup module that cannot be located,
            or fails unexpectedly. Under ``development`` each of these is logged as a
            warning and the addon is skipped.
    """
    from .checks import validate_addon_module
    from .environment import NON_PRODUCTION_ENVIRONMENTS

    fail_closed = env_profile not in NON_PRODUCTION_ENVIRONMENTS
    setup_modules = []

    def unusable(addon_name: str, message: str, cause: Exception | None = None) -> None:
        full_message = f"Addon '{addon_name}': {message}"
        if fail_closed:
            raise ImproperlyConfigured(full_message) from cause
        logger.warning(f"⚠️  {full_message} (skipping in development)")

    for addon_name in addons:
        try:
            addon_module = import_module(addon_name)

            setup_module_path = getattr(addon_module, "__fdm_setup_module__", None)

            if setup_module_path is None:
                unusable(
                    addon_name,
                    "does not define '__fdm_setup_module__', "
                    "so no settings can be loaded from it.",
                )
                continue

            if not validate_addon_module(addon_name, setup_module_path, env_profile):
                continue

            try:
                module_file_path = get_module_path(setup_module_path)
            except (ModuleNotFoundError, ValueError) as e:
                unusable(
                    addon_name,
                    f"could not locate setup module '{setup_module_path}': {e}",
                    e,
                )
                continue

            setup_modules.append((addon_name, module_file_path))
            logger.info(
                f"✓ Loaded addon setup module: {addon_name} → {setup_module_path}"
            )

        except ImproperlyConfigured:
            raise
        except ImportError as e:
            unusable(addon_name, f"could not be imported: {e}", e)
        except Exception as e:
            unusable(addon_name, f"failed unexpectedly while loading: {e}", e)

    return setup_modules


def discover_addon_urls(addons: list[str]) -> list[str]:
    """Discover URL configurations from addons.

    Args:
        addons: List of addon package names.

    Returns:
        Addon URL module paths (e.g., ['addon1.urls', 'addon2.urls']).
    """
    # Filled in place: `fairdm.conf.setup` and `fairdm.conf.urls` hold this same list.
    addon_urls.clear()

    for addon_name in addons:
        try:
            spec = importlib.util.find_spec(f"{addon_name}.urls")
            if spec is not None and spec.origin is not None:
                addon_urls.append(f"{addon_name}.urls")
                logger.info(f"✓ Registered URL config from addon: {addon_name}.urls")
        except Exception as e:
            logger.debug(f"Addon '{addon_name}' has no urls.py: {e}")

    return addon_urls


def load_addons(
    addons: list[str], env_profile: str, discover_schemas: bool = True
) -> list[tuple[str, str]]:
    """Load addon configurations and discover their URLs.

    This is the main entry point for addon integration. It discovers addon setup
    modules (for settings) and addon URL configurations. The packages a portal names
    come first, in the order it names them. The installed schema packages follow, and
    one that the portal also names is loaded once, in the place the portal gave it.

    Args:
        addons: List of addon package names.
        env_profile: The resolved environment name (e.g. "production", "development").
        discover_schemas: Whether to add the installed schema packages.

    Returns:
        ``(addon_name, absolute path to its setup module file)`` pairs, as returned by
        ``discover_addon_setup_modules``.
    """
    named = list(dict.fromkeys(addons))
    if discover_schemas:
        named += [name for name in discover_schema_packages() if name not in named]
    else:
        logger.info(f"Schema package discovery is off ({DISCOVER_SCHEMAS_VARIABLE})")

    logger.info(
        f"Loading {len(named)} addon(s): {', '.join(named) if named else '(none)'}"
    )

    loaded_addons[:] = named
    setup_modules = discover_addon_setup_modules(named, env_profile)

    discover_addon_urls(named)

    return setup_modules
