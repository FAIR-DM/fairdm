"""Short examples for the table schema reference page."""


def schema_headings():
    """The first three headings of the sediment sample file."""
    from sediments.models import SedimentSample

    from fairdm.registry import registry

    schema = registry.get_for_model(SedimentSample).get_table_schema()
    return schema.headings[:3]


def schema_methods(schema):
    """Look up a column, read the descriptor and list the groups of a schema."""
    column = schema.get("local_id")
    descriptor = schema.as_frictionless()
    groups = [group[0] for group in schema.groups()]
    return column, descriptor["name"], groups


def column_members(schema):
    """Read what one column says about itself."""
    column = schema.get("depth")
    return {
        "kind": column.kind_label,
        "importable": column.importable,
        "hint": column.format_hint,
        "aliases": column.shown_aliases,
        "type": column.as_frictionless()["type"],
        "widget": type(column.widget()).__name__,
    }


def builder_functions(config):
    """Build a schema and ask about the field behind one column."""
    from sediments.models import SedimentSample

    from fairdm.contrib.import_export.schema import (
        build_table_schema,
        example_for,
        is_required,
        kind_of,
    )

    schema = build_table_schema(config)
    depth = SedimentSample._meta.get_field("depth")
    return {
        "columns": len(schema.columns),
        "kind": kind_of(depth),
        "required": is_required(depth),
        "example": example_for(schema.get("depth")),
    }


def widget_functions(schema, sample):
    """Pick the widget of a column and write one cell of a record."""
    from fairdm.contrib.import_export.widgets import render_cell, widget_for

    column = schema.get("core_number")
    return type(widget_for(column)).__name__, render_cell(column, sample)


def clean_yes(schema):
    """Read a German "yes" with the boolean widget."""
    from fairdm.contrib.import_export.widgets import BooleanCellWidget

    column = schema.get("local_id")
    return BooleanCellWidget(column).clean("ja")


def definition_methods():
    """Take the definition of the sediment samples and build what it offers."""
    from fairdm.contrib.import_export.definitions import import_definitions

    definition = import_definitions.get("sedimentsample")
    schema = definition.table_schema()
    return definition.kind, schema.slug


def registry_methods():
    """List the definitions a portal holds."""
    from fairdm.contrib.import_export.definitions import import_definitions

    names = [definition.name for definition in import_definitions.all("sample")]
    return import_definitions.format_names(), names
