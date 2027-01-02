"""Base views that add SEO metadata to the django-mvp views."""

from __future__ import annotations

from django import forms
from meta.views import MetadataMixin
from mvp.views import (
    MVPCreateView,
    MVPDeleteView,
    MVPDetailView,
    MVPListView,
    MVPTemplateView,
    MVPUpdateView,
)
from mvp_tables.views import MVPTableView

#: django-tomselect's script in both its builds. ``base.html`` loads it on every page.
PAGE_SCRIPTS = frozenset(
    {
        "django_tomselect/js/django-tomselect.min.js",
        "django_tomselect/js/django-tomselect.js",
    }
)


class PageScriptsAlreadyLoaded:
    """Leave out of a form's media the scripts ``base.html`` loads on every page."""

    @property
    def media(self):
        """Return the form's media without the scripts in ``PAGE_SCRIPTS``.

        Returns:
            The media the form's widgets declare, less those scripts.
        """
        media = super().media
        return forms.Media(
            css=media._css, js=[js for js in media._js if js not in PAGE_SCRIPTS]
        )


def leave_out_page_scripts(filterset):
    """Keep a list's filter form from loading a script the page has already loaded.

    django-mvp writes the filter form's media into the page, and an autocomplete
    filter's media holds django-tomselect's script, which ``base.html`` already loads.
    A script loaded twice runs twice.

    Args:
        filterset: The view's bound filterset, or ``None``.

    Returns:
        The same filterset, its form's media less the scripts every page loads.
    """
    if filterset is not None and not isinstance(
        filterset.form, PageScriptsAlreadyLoaded
    ):
        # django-filter builds a form class for each filterset, so this changes only
        # this request's form.
        form = filterset.form
        form.__class__ = type(
            type(form).__name__, (PageScriptsAlreadyLoaded, type(form)), {}
        )
    return filterset


class FairDMTemplateView(MetadataMixin, MVPTemplateView):
    """Template-only page in the django-mvp layout, with SEO metadata support.

    Extends :class:`mvp.views.MVPTemplateView` with
    :class:`meta.views.MetadataMixin` to inject Open Graph / Twitter Card
    metadata into every response. Use this as the base class for any
    FairDM page that renders a static or lightly dynamic template and
    needs SEO metadata — instead of Django's ``TemplateView`` or
    ``MVPTemplateView`` directly.

    Context:
        meta: Injected by ``MetadataMixin``. Contains Open Graph, Twitter
            Card, and Schema.org metadata derived from view-level attributes
            such as ``title``, ``description``, ``image``, and ``keywords``.
            See :class:`meta.views.MetadataMixin` for the full attribute list.
        page (dict): The page's configuration — ``title``, ``subtitle``,
            ``icon``, ``class``, ``breadcrumbs``. Injected by ``PageMixin``
            via ``MVPTemplateView``.

    Example::

        from fairdm.views import FairDMTemplateView


        class AboutView(FairDMTemplateView):
            template_name = "myapp/about.html"
            title = "About Us"
            description = "Learn about our research data portal."
    """


class FairDMListView(MetadataMixin, MVPListView):
    """Paginated, filterable list page with card layout and SEO metadata support.

    Extends :class:`mvp.views.MVPListView` with
    :class:`meta.views.MetadataMixin`. Use this as the base class for any
    FairDM list page that displays objects as cards or custom list items. The
    search, the sort and the filters all come from one ``filterset_class``.

    For tabular data display (rows and columns), use
    :class:`FairDMTableView` instead.

    Config:
        paginate_by (int): Number of objects per page. Default: ``25``.
        grid (dict): Responsive grid configuration passed to the template as
            ``grid_config``. Keys map to CSS breakpoint helpers (e.g.,
            ``{"cols": 1, "gap": 2}``). Default: ``{"cols": 1, "gap": 2}``.
        list_item_template (str | None): Explicit path to the partial template
            rendered for each list item. When ``None``, auto-derived from the
            model as ``"<app_label>/<model_name>_list_item.html"``.
            Default: ``None``.
        filterset_class: A ``django_filters.FilterSet`` subclass holding the
            page's search (``mvp.filters.SearchFilter``), sort
            (``mvp.filters.SortFilter``) and filters. Default: ``None``.
        filter_layout: A crispy-forms ``Layout`` that says where each filter
            goes. ``ToolbarDropdown`` and ``ToolbarInline`` items sit in the
            toolbar and every other field sits in the filter panel. The search
            and the sort keep their own places. Default: ``None``.

    Override hooks:
        get_queryset(): Return the base queryset (add ``select_related`` /
            ``prefetch_related`` here for performance).
        get_grid_config(): Return the grid breakpoint dict.
        get_list_item_template(): Return the item partial template path.
        get_empty_state_heading() / get_empty_state_message(): Customise
            the empty-state UI.

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
        grid_config (dict): Grid breakpoint configuration from ``grid``.
        list_item_template (str): Resolved item partial template path.
        empty_state (dict): ``{"heading": str, "message": str}``.
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.
        filter: Active ``FilterSet`` instance (when ``filterset_class`` set).
        object_list: The paginated queryset.

    Example::

        import django_filters
        from crispy_forms.layout import Layout
        from mvp.filters import SearchFilter, SortFilter
        from mvp_forms.layout import ToolbarDropdown

        from fairdm.views import FairDMListView
        from .models import Project


        class ProjectFilter(django_filters.FilterSet):
            q = SearchFilter(fields=["name", "uuid"])
            o = SortFilter(options=[("name", "Name (A-Z)", ["name", "pk"])])

            class Meta:
                model = Project
                fields = ["status"]


        class ProjectListView(FairDMListView):
            model = Project
            filterset_class = ProjectFilter
            filter_layout = Layout(ToolbarDropdown("status"))
            grid = {"cols": 1, "sm": 2, "lg": 3}
    """

    paginate_by = 25
    grid = {"cols": 1, "gap": 2}

    def get_filterset(self, filterset_class=None):
        """Return the view's filterset, its form's media less what every page loads.

        Args:
            filterset_class: The class to build, as django-mvp's ``get_filterset``
                takes.

        Returns:
            The bound filterset, or ``None`` when the view has none.
        """
        return leave_out_page_scripts(super().get_filterset(filterset_class))

    def get_breadcrumbs(self):
        """Draw no trail on a top-level list, and lead any other with its type's icon.

        Returns:
            An empty list when django-mvp's trail is only the page's own step. Otherwise
            that trail, its first step carrying the listed type's icon.
        """
        from fairdm.plugins.base import record_kind

        trail = super().get_breadcrumbs()
        # A page at the top of the navigation has no trail: its one step would only
        # repeat the page's own title, and on a phone it costs a row.
        if len(trail) == 1:
            return []
        kind = record_kind(getattr(self, "model", None))
        if trail and kind:
            trail[0] = {**trail[0], "icon": kind}
        return trail


class FairDMDetailView(MetadataMixin, MVPDetailView):
    """Object detail page in the django-mvp layout, with SEO metadata support.

    Extends :class:`mvp.views.detail.MVPDetailView` with
    :class:`meta.views.MetadataMixin`. Use this as the base class for any
    FairDM page that displays a single model instance — instead of Django's
    ``DetailView`` or ``MVPDetailView`` directly.

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
            Set view-level attributes such as ``title``, ``description``, and
            ``image`` to populate Open Graph and Twitter Card tags.
        object: The model instance being displayed.
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.
            The default page title is derived from ``str(self.object)`` via
            ``MVPDetailView``.

    Example::

        from fairdm.views import FairDMDetailView
        from .models import Project


        class ProjectDetailView(FairDMDetailView):
            model = Project
    """


class FairDMCreateView(MetadataMixin, MVPCreateView):
    """Object creation form in the django-mvp layout, with SEO metadata support.

    Thin composition of :class:`mvp.views.edit.MVPCreateView` with
    :class:`meta.views.MetadataMixin`. Adds no attributes of its own;
    all configuration is inherited from the parent classes. Use this as
    the base class for any FairDM create view — instead of Django's
    ``CreateView`` or ``MVPCreateView`` directly.

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
        form: The model form instance.
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.
            Default page title is ``"Create <Verbose Name>"`` via ``MVPCreateView``.

    Example::

        from fairdm.views import FairDMCreateView
        from .models import Dataset


        class DatasetCreateView(FairDMCreateView):
            model = Dataset
            fields = ["name", "project", "visibility"]
            success_url = "list"  # CRUD shorthand resolved by MVPCreateView
    """

    pass


class FairDMUpdateView(MetadataMixin, MVPUpdateView):
    """Object update form in the django-mvp layout, with SEO metadata support.

    Extends :class:`mvp.views.edit.MVPUpdateView` with
    :class:`meta.views.MetadataMixin`. Use this as the base class for any
    FairDM edit/update view — instead of Django's ``UpdateView`` or
    ``MVPUpdateView`` directly.

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
        form: The bound model form instance.
        object: The model instance being updated.
        delete_url (str): URL for the delete action, injected when the delete
            view is registered (see ``MVPUpdateView``).
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.
            Default page title is ``"Update <Verbose Name>"`` via ``MVPUpdateView``.

    Example::

        from fairdm.views import FairDMUpdateView
        from .models import Dataset


        class DatasetUpdateView(FairDMUpdateView):
            model = Dataset
            fields = ["name", "project", "visibility"]
            success_url = "detail"  # CRUD shorthand resolved by MVPUpdateView
    """


class FairDMDeleteView(MetadataMixin, MVPDeleteView):
    """Object deletion confirmation page in the django-mvp layout, with SEO metadata.

    Extends :class:`mvp.views.edit.MVPDeleteView` with
    :class:`meta.views.MetadataMixin`. Use this as the base class for any
    FairDM deletion confirmation view — instead of Django's ``DeleteView``
    or ``MVPDeleteView`` directly.

    Config:
        success_url (str): Required. URL to redirect to after deletion.
            Accepts literal URL paths or CRUD shorthands (e.g. ``"list"``).

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
        object: The model instance to be deleted.
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.

    Example::

        from fairdm.views import FairDMDeleteView
        from .models import Dataset


        class DatasetDeleteView(FairDMDeleteView):
            model = Dataset
            success_url = "list"  # CRUD shorthand resolved by MVPDeleteView
    """


class FairDMTableView(MetadataMixin, MVPTableView):
    """Filtered table list page in the django-mvp layout, with SEO metadata support.

    Extends :class:`mvp_tables.views.MVPTableView` with
    :class:`meta.views.MetadataMixin`. Use this when objects should be
    displayed in a rows-and-columns table (powered by ``django-tables2``)
    rather than as cards or custom list items.

    For card-style or custom-item list pages, use :class:`FairDMListView`
    instead.

    Config:
        table_class (type): **Required.** A ``django_tables2.Table`` subclass
            that defines the columns to display.
        filterset_class: A ``django_filters.FilterSet`` subclass for column
            filtering. Optional but strongly recommended.
        template_name (str): Optional. Without it the page is
            ``table_view.html``: the table in a card, with its title, row
            count, Add button, search, filters and pager drawn for you. Set it
            to ``table_view_fill.html`` to draw the table straight on the
            page, or to a template that extends either and overrides the
            blocks ``page.title_bar``, ``page.toolbar``, ``page.pager``,
            ``page.table`` or ``page.table_container``.
        table_fit (str): ``"screen"`` (the default) fits the card under the app
            header so only the rows scroll, ``"content"`` lets it grow with its
            rows.
        table_filters_as (str): ``"drawer"`` (the default) opens the filters
            from the Filters button, ``"beside"`` puts them in a column next to
            the table.
        toolbar_filters (list[str]): The filterset fields drawn in the toolbar.
        paginate_by (int): Number of rows per page. Default: ``100``.
            ``paginate_by`` is the only page-size control a table view has —
            ``MVPTableView`` switches pagination off entirely when it is
            unset, and passes it explicitly when it is set, which takes
            precedence over ``Table.Meta.per_page``.

    Context:
        meta: SEO metadata object (see :class:`meta.views.MetadataMixin`).
        table: The rendered ``django_tables2.Table`` instance.
        filter: Active ``FilterSet`` instance (when ``filterset_class`` set).
        page (dict): The page's title, icon and breadcrumbs, from ``PageMixin``.

    Example::

        import django_tables2 as tables
        from fairdm.views import FairDMTableView
        from .filters import MeasurementFilter
        from .models import Measurement


        class MeasurementTable(tables.Table):
            class Meta:
                model = Measurement
                fields = ["name", "value", "unit", "created"]


        class MeasurementTableView(FairDMTableView):
            model = Measurement
            table_class = MeasurementTable
            filterset_class = MeasurementFilter
            template_name = "measurements/measurement_table.html"
    """

    paginate_by = 100

    def get_filterset(self, filterset_class=None):
        """Return the view's filterset, its form's media less what every page loads.

        Args:
            filterset_class: The class to build, as django-mvp's ``get_filterset``
                takes.

        Returns:
            The bound filterset, or ``None`` when the view has none.
        """
        return leave_out_page_scripts(super().get_filterset(filterset_class))
