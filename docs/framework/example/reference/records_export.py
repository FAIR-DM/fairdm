"""Examples for the records export reference page."""


def export_cores(schema, cores):
    """Write the rows of a table in CSV and name the format's extension."""
    from fairdm.contrib.import_export.exports import TableExport, format_for

    extension = format_for("csv").extension
    response = TableExport(schema).response(cores, "csv", "Core 14 samples")
    return extension, response
