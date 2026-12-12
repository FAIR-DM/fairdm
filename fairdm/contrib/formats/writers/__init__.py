"""Writers that turn a record into the text of a metadata format."""


def overview_of(record, request):
    """Give the overview plugin of a project, dataset, sample or measurement.

    The plugin is set up for the request, so what it works out for the page, such as
    the citation and the schema.org description, is what a writer reads.

    Args:
        record: A project, dataset, sample or measurement.
        request: The current request.

    Returns:
        The record's overview plugin.
    """
    from fairdm.contrib.formats.registry import kind_of
    from fairdm.contrib.plugins import registry
    from fairdm.core.dataset.models import Dataset
    from fairdm.core.measurement.models import Measurement
    from fairdm.core.plugins import RecordOverviewPlugin
    from fairdm.core.project.models import Project
    from fairdm.core.sample.models import Sample

    model = {
        "project": Project,
        "dataset": Dataset,
        "sample": Sample,
        "measurement": Measurement,
    }[kind_of(record)]
    plugin_class = next(
        cls
        for cls, options in registry.get_plugins_for_model(model)
        if issubclass(cls, RecordOverviewPlugin)
    )
    plugin = plugin_class()
    plugin.registered_model = model
    lookup = registry.lookup_for(model)
    plugin.setup(
        request,
        **{kwarg: getattr(record, field) for kwarg, field in lookup.items()},
    )
    return plugin
