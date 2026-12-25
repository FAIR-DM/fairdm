from sediments.models import SedimentSample

from fairdm.contrib.import_export.definitions import ImportDefinition, register

register(
    ImportDefinition(
        name="core-sheets",
        model=SedimentSample,
        formats=("csv", "xlsx"),
    )
)
