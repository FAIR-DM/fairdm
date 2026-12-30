"""Plugin mixin base class for extending model detail views."""

from __future__ import annotations

import contextlib
from functools import cached_property
from typing import TYPE_CHECKING, Any, ClassVar

from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Model
from django.forms.widgets import Media
from django.urls import URLPattern, path
from django.utils.text import capfirst
from django.utils.translation import gettext as _
from django.views.generic.base import View

from .access import can_open

if TYPE_CHECKING:
    from collections.abc import Callable

    from django.http import HttpRequest
    from django_stubs_ext import StrOrPromise


class Plugin(PermissionRequiredMixin, View):
    """Mixin that turns a Django class-based view into a page attached to a core record.

    Attributes:
        registered_model: The model this mount serves. Bound per mount by ``as_view``, so
            a plugin registered against two models serves each independently.
        plugin_class: The plugin that owns this view. None on every class, a plugin's and an
            additional view's alike. ``as_view`` binds the declaring plugin on the instance
            of an additional view. Access is not read from it: each view is decided by its
            own ``check`` and ``permission``.
        name: Unique identifier per model. Defaults to the slugified class name.
        url_path: URL path segment. ``""`` uses the name, ``None`` mounts without a base
            path, and any other string is used as given.
        permission: Permission or permissions required to open the page.
        check: Predicate ``(request, obj)`` or bool deciding whether the page opens.
        model: The model the view itself names, as any Django view does. A view naming
            a model other than the mounted one finds its own object through it.
        menu: The navigation menu bound per mount by ``as_view``.
        extra_views: Additional view classes belonging to this plugin. Read through
            ``get_extra_views``.
        page_title: Last entry of the breadcrumb trail (#112).
        slug_field: Model field used to find the record.
        slug_url_kwarg: URL keyword argument holding the record's slug.
    """

    registered_model: ClassVar[type[Model] | None] = None

    plugin_class: ClassVar[type[Plugin] | None] = None

    name: ClassVar[str | None] = None
    url_path: ClassVar[str | None] = ""
    permission: ClassVar[str | None] = None
    check: ClassVar[Callable[[HttpRequest, Model | None], bool] | bool | None] = True
    model: ClassVar[type[Model] | None] = None
    menu: ClassVar[dict[str, Any] | None] = None
    extra_views: ClassVar[list[type[Plugin]]] = []

    page_title: StrOrPromise = ""
    slug_field = "uuid"
    slug_url_kwarg = "uuid"

    @classmethod
    def get_name(cls) -> str:
        """Return the plugin name, the slugified class name unless ``name`` is set.

        Returns:
            The name used for URL naming and identification.
        """
        if cls.name:
            return cls.name
        from .utils import slugify

        return slugify(cls.__name__)

    @classmethod
    def get_url_path(cls) -> str | None:
        """Return the URL path segment.

        Returns:
            The segment, such as ``"analysis"``, or None when ``url_path`` is None
            (no base path).
        """
        if cls.url_path is None:
            return None
        if cls.url_path:
            return cls.url_path
        return cls.get_name()

    @classmethod
    def get_extra_views(cls) -> list[type[Plugin]]:
        """Return the additional view classes belonging to this plugin.

        Returns:
            A new list copied from ``extra_views``.
        """
        return list(cls.extra_views or [])

    @classmethod
    def get_urls(cls, menu_class=None, model=None) -> list[URLPattern]:
        """Build one flat URL pattern for the plugin and one for each view it owns.

        Patterns are named ``<plugin>`` and ``<plugin>-<child>``, with no nested namespace.

        Args:
            menu_class: The menu bound to each mount.
            model: The model bound to each mount, so one plugin registered against two
                records serves each independently.

        Returns:
            The URL patterns.
        """
        base_name = cls.get_name()
        base_path = cls.get_url_path()
        prefix = f"{base_path}/" if base_path is not None else ""

        def mount(view_class, owner=None):
            return view_class.as_view(
                menu=menu_class,
                registered_model=model,
                plugin_class=owner,
            )

        patterns = [path(prefix, mount(cls), name=base_name)]
        for extra in cls.get_extra_views():
            segment = extra.get_url_path()
            segment = f"{segment}/" if segment else ""
            patterns.append(
                path(
                    f"{prefix}{segment}",
                    mount(extra, owner=cls),
                    name=f"{base_name}-{extra.get_name()}",
                )
            )
        return patterns

    @cached_property
    def base_object(self) -> Model | None:
        """The core record this plugin hangs from, or None on a page with no model.

        Distinct from ``self.object``, which the view class manages for itself. An
        error raised while looking the record up propagates, so the page never opens
        without its record.

        Returns:
            The record, or None when the plugin is mounted on no model.
        """
        if not self.registered_model:
            return None
        return self.get_base_object()

    def get_base_object(self) -> Model:
        """Fetch the core record named by the address, using the model's declared addressing.

        Returns:
            The record.

        Raises:
            ValueError: The mount has no model, or none of the model's lookup kwargs are in the URL.
        """
        from django.shortcuts import get_object_or_404

        from .registration import registry

        if not self.registered_model:
            msg = f"Plugin {self.__class__.__name__} has no associated model"
            raise ValueError(msg)

        lookup = registry.lookup_for(self.registered_model)
        filters = {
            field: self.kwargs[kwarg]
            for kwarg, field in lookup.items()
            if kwarg in self.kwargs
        }
        if not filters:
            # Kept for plugins mounted by a URL configuration that predates declared addressing.
            if pk := self.kwargs.get("pk"):
                filters = {"pk": pk}
            else:
                msg = (
                    f"Plugin {self.__class__.__name__} is mounted without any of the lookup "
                    f"kwargs {sorted(lookup)} its model declares"
                )
                raise ValueError(msg)

        record: Model = get_object_or_404(every_row(self.registered_model), **filters)
        return record

    def get_queryset(self):
        """Resolve the view's own object as the view says, else through the served type.

        A view that sets ``queryset``, or names a ``model`` other than the one it is
        mounted on, finds its object through that. Otherwise the object is read through
        every row of the served model (:func:`every_row`), as ``get_base_object`` does.
        """
        if getattr(self, "queryset", None) is not None:
            return super().get_queryset()
        if self.model is not None and self.model is not self.registered_model:
            return super().get_queryset()
        model = self.registered_model or self.model
        if model is None:
            return super().get_queryset()
        return every_row(model).all()

    def handle_no_permission(self):
        """Answer 404 to a reader who may not see the record.

        The address then confirms nothing about the record.

        Raises:
            Http404: The reader may not see the record.
        """
        from django.http import Http404

        from .access import record_is_visible

        obj = self.base_object
        if obj is not None and not record_is_visible(self.request, obj):
            kind = obj._meta.concrete_model._meta.verbose_name
            raise Http404(_("No %(kind)s matches the given query.") % {"kind": kind})
        return super().handle_no_permission()

    def has_permission(self) -> bool:
        """Decide with :func:`~fairdm.plugins.access.can_open`, as the tab does.

        Returns:
            Whether the reader may open the page.

        Raises:
            Http404: The page is mounted on a model and its record was not found.
        """
        from django.http import Http404

        obj = self.base_object
        if obj is None and self.registered_model:
            raise Http404(_("No record matches the given query."))
        return can_open(self.__class__, self.request, obj)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        """Add the core record, breadcrumbs, the plugin menu and the plugin's media."""
        context: dict[str, Any]
        context = super().get_context_data(**kwargs)  # type: ignore[misc]

        context["base_object"] = self.base_object

        # Templates that predate `base_object` read `object`.
        if not context.get("object"):
            context["object"] = getattr(self, "object", None) or self.base_object

        context["breadcrumbs"] = self.get_finished_breadcrumbs()

        # The base template renders the local tab navigation when `plugin_menu` is present.
        context["plugin_menu"] = self.menu
        # The active tab is underlined in the colour of the record's type.
        context["record_kind"] = record_kind(self.registered_model)
        if hasattr(self, "Media"):
            context["plugin_media"] = Media(self.Media)
        else:
            context["plugin_media"] = None

        return context

    def get_page_context(self) -> dict[str, Any]:
        """Draw the header's trail from :meth:`get_finished_breadcrumbs`."""
        page: dict[str, Any] = super().get_page_context()  # type: ignore[misc]
        page["breadcrumbs"] = self.get_finished_breadcrumbs()
        return page

    def get_finished_breadcrumbs(self) -> list[dict[str, Any]]:
        """Return :meth:`get_breadcrumbs` passed through :func:`finish_trail`."""
        return finish_trail(self.get_breadcrumbs(), record_kind(self.registered_model))

    def get_breadcrumbs(self) -> list[dict[str, Any]]:
        """Build the breadcrumb trail from the model, the record and the page title.

        Returns:
            Breadcrumb dicts with a ``text`` key and, where a link resolves, an ``href``.
        """
        from django.urls import NoReverseMatch
        from django.urls import reverse as django_reverse

        breadcrumbs: list[dict[str, Any]] = []
        record_class = record_crumb_class(self.registered_model)
        obj = self.base_object

        # The trail starts at the list of the record's own type: a soil sample's starts
        # at the soil samples, which is a page, where the plugin may be mounted on every
        # sample. A type with no list page gets no step, as every step but the last
        # must be a page to go to.
        models = [type(obj)] if obj is not None else []
        if self.registered_model:
            models.append(self.registered_model)
        for meta in (model._meta for model in models):
            with contextlib.suppress(NoReverseMatch):
                href = django_reverse(f"{meta.model_name}-list")
                text = capfirst(meta.verbose_name_plural)
                breadcrumbs.append({"text": text, "href": href})
                break

        if obj is not None:
            # Not cut short here: the trail truncates with an ellipsis only when it runs out of
            # room in the header.
            entry = {"text": str(obj)}
            if record_class:
                entry["class"] = record_class
            get_absolute_url = getattr(obj, "get_absolute_url", None)
            if callable(get_absolute_url):
                with contextlib.suppress(Exception):
                    entry["href"] = get_absolute_url()
            breadcrumbs.append(entry)

        if self.page_title:
            breadcrumbs.append({"text": self.page_title})

        return breadcrumbs


def finish_trail(trail: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """Give a core record's trail its icon and make its last step the current page.

    Args:
        trail: The breadcrumb dicts a plugin built.
        kind: The core record type the plugin serves, or an empty string.

    Returns:
        A copy of the trail. A core record type's icon is on its first step, which is
        also what that step shrinks to on a narrow trail. The last step has no link, so
        it is drawn as the current page, as it is on a record's own overview.
    """
    trail = [dict(crumb) for crumb in trail]
    if trail and kind:
        trail[0]["icon"] = kind
    if trail:
        trail[-1].pop("href", None)
    return trail


def record_kind(model: type[Model] | None) -> str:
    """Return the core record type a model is, of any registered type.

    Args:
        model: The model a plugin serves.

    Returns:
        ``"project"``, ``"dataset"``, ``"sample"`` or ``"measurement"``, and an empty string
        for anything else.
    """
    from fairdm.core.dataset.models import Dataset
    from fairdm.core.measurement.models import Measurement
    from fairdm.core.project.models import Project
    from fairdm.core.sample.models import Sample

    if model is None:
        return ""
    for kind, base in (
        ("project", Project),
        ("dataset", Dataset),
        ("sample", Sample),
        ("measurement", Measurement),
    ):
        if issubclass(model, base):
            return kind
    return ""


def record_crumb_class(model: type[Model] | None) -> str:
    """Return the classes that mark a core record's breadcrumb with its record type's colour.

    Args:
        model: The model a plugin serves.

    Returns:
        ``"record-crumb record-<type>"`` for a project, dataset, sample or measurement, of any
        registered type, and an empty string for anything else.
    """
    kind = record_kind(model)
    return f"record-crumb record-{kind}" if kind else ""


def every_row(model):
    """Return the manager that reaches every row of a model a plugin page serves.

    A project, dataset, sample or measurement is read through ``all_objects``, past the
    default manager that leaves out what is not released, so a reader with a level on a
    private record reaches it: ``can_open`` applies visibility first. Any other model,
    such as a person, is read through its default manager.

    Args:
        model: The served model, or a registered subtype.

    Returns:
        The manager.
    """
    from fairdm.contributors.access import RecordAccess

    core = getattr(model, "type_of", None) or model
    if RecordAccess.is_core_model(core):
        return model.all_objects
    return model._default_manager
