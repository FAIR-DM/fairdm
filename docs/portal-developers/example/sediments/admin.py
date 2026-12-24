from fairdm.core.measurement.admin import MeasurementChildAdmin


class GrainSizeMeasurementAdmin(MeasurementChildAdmin):
    list_display = [*MeasurementChildAdmin.list_display, "method", "value"]
    list_filter = [*MeasurementChildAdmin.list_filter, "method"]
    search_fields = [*MeasurementChildAdmin.search_fields, "method"]
    fieldsets = [
        (None, {"fields": ["name", "sample", "dataset", "image"]}),
        ("Grain size", {"fields": ["method", "value", "uncertainty"]}),
        (
            "Location",
            {
                "fields": ["location", "location_elevation", "location_uncertainty"],
                "classes": ["collapse"],
            },
        ),
    ]
