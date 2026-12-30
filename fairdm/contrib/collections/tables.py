"""Table classes and column helpers for sample and measurement listings."""

import django_tables2 as tables
from controlled_vocabularies.fields import MultiConceptField
from django.core.exceptions import FieldDoesNotExist
from django.db.models import Case, F, When
from django.template.defaultfilters import floatformat
from django.utils.html import format_html, format_html_join
from django.utils.translation import gettext_lazy as _
from django_tables2.utils import Accessor
from easy_icons import icon


def render_concept_many_to_many(value):
    """Render a concept many-to-many value as comma-separated links.

    Args:
        value: The related manager for the concept field.

    Returns:
        HTML with one link per concept, or an empty string when there are none.
    """
    if not value:
        return ""

    return format_html_join(
        ", ",
        '<a href="{}">{}</a>',
        ((concept.uri, concept.display_label()) for concept in value.all()),
    )


field_map = {
    "CharField": "char",
    "TextField": "char",
    "IntegerField": "num",
    "BigIntegerField": "num",
    "PositiveIntegerField": "num",
    "PositiveSmallIntegerField": "num",
    "SmallIntegerField": "num",
    "BooleanField": "bool",
    "DateField": "date",
    "DateTimeField": "datetime",
    "TimeField": "time",
    "DecimalField": "num",
    "FloatField": "num",
    "ForeignKey": "rel",
    "ManyToManyField": "rel",
}


class BaseTable(tables.Table):
    """Base table for all listings, adding type-based column classes and header tooltips.

    Args:
        *args: Passed to ``django_tables2.Table``.
        **kwargs: Passed to ``django_tables2.Table``.

    Attributes:
        id: The hidden column holding the record's database ID.
        dataset: The dataset icon column.
    """

    id = tables.Column(verbose_name=_("ID"), visible=False)
    dataset = tables.Column(orderable=False, verbose_name="")

    def render_dataset(self, value, record):
        """Link the dataset icon where the viewer may open the dataset.

        A listing marks its rows with ``with_open_parents(user)``, and the mark decides.
        A row without it is linked when the dataset is public.
        """
        if dataset_is_open(record, value):
            return format_html(
                '<a href="{}">{}</a>', value.get_absolute_url(), icon("dataset")
            )
        return icon("dataset")

    def render_latitude(self, value):
        """Show the latitude to five decimal places, about a metre, as a record's page does."""
        return floatformat(value, 5)

    def render_longitude(self, value):
        """Show the longitude to five decimal places, about a metre, as a record's page does."""
        return floatformat(value, 5)

    def value_dataset(self, value):
        """Export the dataset's UUID."""
        return value.uuid

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_columns["id"].visible = False

        self.configure_column_attrs()

        self.update_concept_field_render_methods()

    def configure_column_attrs(self):
        """Set each column's type and name CSS classes and its header tooltip from the model field."""
        model = getattr(self._meta, "model", None)

        for bound_col in self.columns:
            col = getattr(bound_col, "column", bound_col)

            # An accessor such as 'sample__location__x' looks up its first part.
            fname = getattr(col, "accessor", None) or getattr(col, "name", "")
            field_name_for_lookup = Accessor(str(fname)).bits[0] if fname else ""

            db_field = None
            field_type = "CharField"
            if model and field_name_for_lookup:
                try:
                    db_field = model._meta.get_field(field_name_for_lookup)
                    field_type = db_field.get_internal_type()
                except Exception:
                    field_type = "CharField"

            field_type_class = field_map.get(field_type, "char")
            field_name_class = f"col-{fname.replace('_', '-')}" if fname else ""
            classes = f"{field_type_class} {field_name_class}".strip()

            td = col.attrs.setdefault("td", {})
            current = td.get("class", "")
            td["class"] = f"{classes} {current if current else ''}".strip()

            th = col.attrs.setdefault("th", {})
            current_th = th.get("class", "")
            th["class"] = f"{classes} {current_th if current_th else ''}".strip()

            help_text = getattr(db_field, "help_text", "") if db_field else ""
            if help_text:
                th["title"] = str(help_text)

    def update_concept_field_render_methods(self):
        """Render concept many-to-many columns as links."""
        model = self._meta.model
        if model is None:
            return
        for c in self.columns.columns.values():
            try:
                field = model._meta.get_field(c.accessor)
            except FieldDoesNotExist:
                continue
            if isinstance(field, MultiConceptField):
                c.render = render_concept_many_to_many


class SampleTable(BaseTable):
    """Listing table for samples."""

    name = tables.Column(linkify=True)
    # A geometry field has no `y` lookup to order by.
    latitude = tables.Column(
        accessor="location__y", verbose_name=_("Latitude"), orderable=False
    )
    longitude = tables.Column(
        accessor="location__x", verbose_name=_("Longitude"), orderable=False
    )

    class Meta:
        attrs = {
            "class": "table table-striped table-hover table-pin-cols overflow-auto align-middle mb-0"
        }
        sequence = ("dataset", "name", "...")
        # Kept in view while the table scrolls sideways.
        row_headers = "dataset"
        # `added` is not unique, so paging needs `id` as a tie-break. `id` is always a column.
        order_by = ("added", "id")


class MeasurementTable(BaseTable):
    """Listing table for measurements."""

    name = tables.Column(linkify=True, verbose_name=_("Name"))
    sample = tables.Column()
    # The queryset carries `effective_location` from `with_effective_location(user)`: the
    # measurement's own point, else its sample's for a viewer who may open the sample.
    latitude = tables.Column(
        accessor="effective_location__y", verbose_name=_("Latitude"), orderable=False
    )
    longitude = tables.Column(
        accessor="effective_location__x", verbose_name=_("Longitude"), orderable=False
    )

    class Meta:
        attrs = {
            "class": "table table-striped table-hover table-pin-cols overflow-auto align-middle mb-0"
        }
        sequence = ("dataset", "name", "...")
        # Kept in view while the table scrolls sideways.
        row_headers = "dataset"
        # `modified` is not unique, so paging needs `id` as a tie-break.
        order_by = ("-modified", "id")

    def order_sample(self, queryset, is_descending):
        """Order by the sample's name, with the samples the viewer may not open last.

        Where the rows carry ``sample_open``, only the rows with an openable sample are ordered by
        name. The rest sort as one block after them, left to the table's primary-key tie-break in
        either direction, so the order reveals neither which measurements share a hidden sample
        nor where its name would fall. Elsewhere the rows are ordered by the sample's name.

        Args:
            queryset: The rows to order.
            is_descending: Whether the reader asked for the descending order.

        Returns:
            The ordered rows, and ``True`` to say the column ordered them itself.
        """
        if "sample_open" not in queryset.query.annotations:
            return (
                queryset.order_by("-sample__name" if is_descending else "sample__name"),
                True,
            )
        name = Case(When(sample_open=True, then=F("sample__name")))
        return (
            queryset.order_by(
                "-sample_open", name.desc() if is_descending else name.asc()
            ),
            True,
        )

    def render_sample(self, value, record):
        """Link the sample where the viewer may open it, else say that it is not shown.

        A listing marks its rows with ``with_open_parents(user)``, and ``sample_open``
        decides: the sample is named and linked exactly when the viewer may see it,
        which includes a viewer credited on it. A row without the mark links a sample
        anyone may see.

        Args:
            value: The measurement's sample.
            record: The measurement's row.

        Returns:
            The sample's name as a link, or a word saying it is not shown to the viewer.
        """
        sample_open = getattr(record, "sample_open", None)
        if sample_open is None:
            sample_open = value.open_to_everyone
        if sample_open:
            return format_html('<a href="{}">{}</a>', value.get_absolute_url(), value)
        return _("Not shown")


def dataset_is_open(record, dataset) -> bool:
    """Say whether a row's dataset may be opened by the viewer.

    Args:
        record: The row, marked with ``dataset_open`` by ``with_open_parents(user)`` or
            not.
        dataset: The row's dataset.

    Returns:
        The mark when the row carries it, else whether the dataset is public.
    """
    dataset_open = getattr(record, "dataset_open", None)
    if dataset_open is None:
        return bool(dataset.open_to_everyone)
    return bool(dataset_open)
