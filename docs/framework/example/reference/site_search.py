"""Examples for the site search reference page."""


def a_kind_of_sediment_cores():
    from django.utils.translation import gettext_lazy as _

    from fairdm.core.sample.filters import SampleFilter
    from fairdm.core.sample.models import Sample
    from fairdm.search import RecordKind

    class SedimentKind(RecordKind):
        name = "sediments"
        label = _("Sediment cores")
        icon = "sample"
        description = _("Cores from the lake")
        filterset_class = SampleFilter
        ordering = ("name", "pk")

        def records(self, user):
            return Sample.all_objects.visible_to(user)

        def describe(self, item):
            return "Sediment core", item.local_id

    return SedimentKind


def read_a_kind():
    from fairdm.search import DatasetKind

    return DatasetKind.name  # "datasets"


def find_with_a_kind(request):
    from fairdm.search import SampleKind

    results = SampleKind().find("LC-14", request)
    return [SampleKind().result(item) for item in results]


def set_the_search_limits():
    return {
        "DEFAULT_THROTTLE_RATES": {
            "search_anon_burst": "60/minute",
            "search_panel_anon_burst": "240/minute",
            "search_anon_day": "5000/day",
        }
    }


def wait_for_a_visitor(request, view):
    from fairdm.throttling import SearchAnonBurstThrottle, seconds_to_wait

    return seconds_to_wait(request, view, [SearchAnonBurstThrottle])


def register_the_kinds():
    from fairdm.search import register_kinds

    register_kinds()
