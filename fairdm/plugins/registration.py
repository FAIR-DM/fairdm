"""Plugin registry for managing plugin/model associations."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple, cast

from django.core.exceptions import FieldDoesNotExist
from django.db.models import Model
from django.urls import URLPattern, URLResolver, include, path
from django.utils.text import slugify as slugify_text
from flex_menu import Menu, MenuItem, root

from .access import menu_check

if TYPE_CHECKING:
    from .base import Plugin

    #: A plugin class with the keyword arguments given to ``register``.
    Registration = tuple[type[Plugin], dict[str, Any]]


class Attachment(NamedTuple):
    """Where the plugins registered against one model attached, or why they did not.

    Attributes:
        model: The model the plugins are registered against.
        plugins: The names of the registered plugin classes.
        address: The route the model's records are served beneath, such as
            ``/stations/<str:uuid>/``, or None when it has no attachment point.
        problem: Why the model has no attachment point, or None when it has one.
    """

    model: type[Model]
    plugins: list[str]
    address: str | None
    problem: str | None


class PluginRegistry:
    """Track which plugins are registered for each model and how records are addressed.

    The registry builds each model's URL patterns and navigation menu.

    Attributes:
        DEFAULT_ROUTE: The route fragment for a record when its model declares none.
        DEFAULT_LOOKUP: The URL kwarg to model field map used when its model declares none.

    Example:
        Register a plugin for a model::

            from fairdm import plugins


            @plugins.register(Sample, label="My Plugin", icon="star", order=10)
            class MyPlugin(Plugin, TemplateView): ...
    """

    DEFAULT_ROUTE = "<str:uuid>"
    DEFAULT_LOOKUP: ClassVar[dict[str, str]] = {"uuid": "uuid"}

    def __init__(self) -> None:
        self._addressing: dict[type[Model], tuple[str, dict[str, str]]] = {}
        self.declared_prefixes: dict[type[Model], str] = {}
        # Each entry pairs a plugin class with the keyword arguments given to `register`.
        self._registry: dict[type[Model], list[Registration]] = {}

    def register(self, *models: type[Model], **kwargs):
        """Return a decorator that registers a plugin with one or more models.

        Args:
            *models: The base model classes to register the plugin against.
            **kwargs: Registration options such as ``label``, ``icon``, ``order`` and
                ``menu``, kept with the plugin for building its navigation entry.

        Returns:
            A decorator that adds the plugin class to the registry and returns it.

        Example:
            Restrict a plugin to one subtype::

                @plugins.register(Sample)
                class AnalysisPlugin(Plugin, TemplateView):
                    check = is_instance_of(RockSample)
        """

        def decorator(plugin_class: type[Plugin]) -> type[Plugin]:
            from .checks import validate_models, validate_registration

            validate_models(plugin_class, models)
            for model in models:
                existing = self._registry.setdefault(model, [])
                validate_registration(plugin_class, model, existing)
                existing.append((plugin_class, kwargs))

            return plugin_class

        return decorator

    def declare_addressing(
        self,
        model: type[Model],
        route: str,
        lookup: dict[str, str],
        prefix: str | None = None,
    ) -> None:
        """Declare how a record of ``model`` appears in an address.

        Args:
            model: The record type.
            route: The route fragment, such as ``"<str:lon>/<str:lat>"``.
            lookup: URL kwarg to model field, such as ``{"lon": "x", "lat": "y"}``.
            prefix: The segment its records are served beneath, when it is not the
                model's plural name.

        Raises:
            ValueError: A lookup name is not captured by the route.
        """
        missing = [kwarg for kwarg in lookup if f":{kwarg}>" not in route]
        if missing:
            msg = (
                f"declare_addressing({model.__name__}): lookup names {missing} which the route "
                f"{route!r} does not capture"
            )
            raise ValueError(msg)
        self._addressing[model] = (route, dict(lookup))
        if prefix is not None:
            self.declared_prefixes[model] = prefix.strip("/")

    def get_addressing(self, model: type[Model]) -> tuple[str, dict[str, str]]:
        """Return the route fragment and lookup map for a record type.

        Args:
            model: The record type.

        Returns:
            The declared ``(route, lookup)`` pair, or the defaults.
        """
        return self._addressing.get(
            model, (self.DEFAULT_ROUTE, dict(self.DEFAULT_LOOKUP))
        )

    def route_for(self, model: type[Model]) -> str:
        """Return the route fragment a URL configuration mounts this record's plugins beneath.

        Args:
            model: The record type.

        Returns:
            The route fragment.
        """
        return self.get_addressing(model)[0]

    def lookup_for(self, model: type[Model]) -> dict[str, str]:
        """Return the URL kwarg to model field map for resolving and reversing a record.

        Args:
            model: The record type.

        Returns:
            The lookup map.
        """
        return self.get_addressing(model)[1]

    def prefix_for(self, model: type[Model]) -> str:
        """Return the segment a record type's records are served beneath.

        Args:
            model: The record type.

        Returns:
            The declared prefix, or the model's plural name as a slug.
        """
        declared = self.declared_prefixes.get(model)
        if declared is not None:
            return declared
        return slugify_text(str(model._meta.verbose_name_plural))

    def attachment_problem(self, model: type[Model]) -> str | None:
        """Say why a record type cannot be served, or None when it can.

        Args:
            model: The record type.

        Returns:
            The reason, or None.
        """
        if model._meta.abstract:
            return f"{model.__name__} is abstract, so it has no records"
        parents = list(model._meta.parents)
        if model._meta.proxy:
            parents = [cast(type[Model], model._meta.concrete_model)]
        if parents:
            parent = parents[0].__name__
            return (
                f"{model.__name__} is served beneath {parent}'s address, so register "
                f"the plugin against {parent}, narrowed with is_instance_of when it "
                f"is for one type"
            )
        for field in self.lookup_for(model).values():
            try:
                model._meta.get_field(field)
            except FieldDoesNotExist:
                return (
                    f"{model.__name__} has no field {field!r}, which its address "
                    f"finds its record by"
                )
        return None

    def attachments(self) -> list[Attachment]:
        """Report where the plugins registered against each model attached.

        Returns:
            One entry per model with a plugin registered against it, ordered by name.
        """
        entries = []
        for model, registered in self._registry.items():
            problem = self.attachment_problem(model)
            address = None
            if problem is None:
                address = f"/{self.prefix_for(model)}/{self.route_for(model)}/"
            entries.append(
                Attachment(
                    model=model,
                    plugins=[plugin_class.__name__ for plugin_class, _ in registered],
                    address=address,
                    problem=problem,
                )
            )
        return sorted(entries, key=lambda entry: entry.model.__name__)

    def mounted_urls(self) -> list[URLResolver]:
        """Build the address of every model a plugin is registered against.

        A model's records are served beneath its prefix and its route, in a namespace
        named for the model. A model with no attachment point is left out.

        Returns:
            The patterns, for the root URL configuration to include.
        """
        patterns = []
        for model in list(self._registry):
            if self.attachment_problem(model) is not None:
                continue
            patterns.append(
                path(
                    f"{self.prefix_for(model)}/{self.route_for(model)}/",
                    include(
                        (
                            self.get_urls_for_model(model),
                            cast(str, model._meta.model_name),
                        )
                    ),
                )
            )
        return patterns

    def get_plugins_for_model(self, model: type[Model]) -> list[Registration]:
        """Return the plugins registered for a model.

        Args:
            model: The model class.

        Returns:
            The registered ``(plugin class, options)`` entries, empty when there are none.
        """
        return self._registry.get(model, [])

    def get_plugin_menu_for_model(self, model: type[Model]) -> Menu:
        """Return the navigation menu for a record type, creating it on first use.

        Args:
            model: The record type.

        Returns:
            The menu named ``<Model>Menu``.
        """
        menu_name = f"{model.__name__}Menu"
        menu = root.get(menu_name)
        if menu is None:
            menu = Menu(menu_name)
            root.append(menu)
        return menu

    def get_urls_for_model(self, model: type[Model]) -> list[URLPattern]:
        """Collect the URL patterns of every plugin registered for a model and build its menu.

        Args:
            model: The model class.

        Returns:
            URL patterns suitable for ``include()``.
        """
        plugin_menu = self.get_plugin_menu_for_model(model)
        # Rebuilt, not appended to, so calling this twice does not duplicate menu entries.
        plugin_menu.children = type(plugin_menu.children)()
        url_patterns: list[URLPattern] = []

        for plugin_class, kwargs in self.get_plugins_for_model(model):
            url_patterns.extend(
                plugin_class.get_urls(menu_class=plugin_menu, model=model)
            )
            if kwargs.get("menu") is not False:
                plugin_menu.append(self.configure_tab(plugin_class, model, **kwargs))
        self.sort_menu(plugin_menu)
        return url_patterns

    def configure_tab(
        self, plugin_class: type[Plugin], model: type[Model], **kwargs
    ) -> MenuItem:
        """Build the navigation entry for a registration.

        Args:
            plugin_class: The registered plugin.
            model: The model it is registered against.
            **kwargs: The registration options: ``label``, ``icon`` and ``order``.

        Returns:
            The menu item, visible only when the plugin's page opens.
        """
        label = kwargs.get("label") or plugin_class.get_name().replace("-", " ").title()
        name = plugin_class.get_name()
        view_name = f"{cast(str, model._meta.model_name).lower()}:{name}"
        item = MenuItem(
            label,
            view_name=view_name,
            # Never the author's predicate: flex_menu calls check(request, **kwargs) and catches nothing.
            check=menu_check(plugin_class),
            extra_context={
                "label": label,
                "icon": kwargs.get("icon", "circle"),
            },
        )
        # flex_menu has no ordering of its own, so `sort_menu` applies this once all entries exist.
        item.plugin_order = kwargs.get("order", 0)
        return item

    def sort_menu(self, menu: Menu) -> None:
        """Order a record's entries by declared position rather than registration order.

        Args:
            menu: The menu to sort in place.
        """
        ordered = sorted(
            menu.children, key=lambda child: getattr(child, "plugin_order", 0)
        )
        menu.children = type(menu.children)(ordered)


registry = PluginRegistry()
