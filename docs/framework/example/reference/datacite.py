"""The DataCite writer calls of the DataCite writer reference page."""


def describe(dataset, request):
    from fairdm.contrib.formats.writers.datacite import DataCite

    writer = DataCite(dataset, request)
    publisher = writer.data["publisher"]  # the current site's name
    return publisher, writer.to_xml()


def write_both(dataset, request):
    from fairdm.contrib.formats.writers.datacite import write_json, write_xml

    return write_json(dataset, request), write_xml(dataset, request)
