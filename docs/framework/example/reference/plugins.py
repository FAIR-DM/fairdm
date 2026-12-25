"""Short examples for the plugins reference page."""


def analysis_plugin():
    """Declare a plugin page that only opens on sediment samples."""
    from sediments.models import SedimentSample

    from fairdm.plugins import Plugin, is_instance_of
    from fairdm.views import FairDMTemplateView

    class Analysis(Plugin, FairDMTemplateView):
        name = "grain-size-analysis"
        url_path = "analysis"
        permission = "sediments.view_sedimentsample"
        check = staticmethod(is_instance_of(SedimentSample))

    return Analysis


def plugin_methods(plugin):
    """Ask a plugin class for its name, segment and extra pages."""
    return plugin.get_name(), plugin.get_url_path(), plugin.get_extra_views()


def request_address(sample):
    """Give the address of the page the loans plugin adds."""
    from fairdm.plugins import reverse

    return reverse(sample, "loans-loan-request")


def station_patterns(Station):
    """Mount the plugins of a record type of the portal's own."""
    from django.urls import include, path

    from fairdm.plugins import registry

    return [
        path(
            f"stations/{registry.route_for(Station)}/",
            include((registry.get_urls_for_model(Station), "station")),
        ),
    ]


def registry_methods(model):
    """Read how a record type is addressed and which plugins it has."""
    from fairdm.plugins import registry

    plugins = registry.get_plugins_for_model(model)
    return registry.route_for(model), registry.lookup_for(model), len(plugins)


def declare_station(Station):
    """Identify the records of a type by a code instead of the uuid."""
    from fairdm.plugins import registry

    registry.declare_addressing(Station, route="<str:code>", lookup={"code": "code"})


def access_functions(request, sample, plugin):
    """Ask whether the viewer is on the team and may open a plugin page."""
    from fairdm.plugins import can_open, holds_level

    on_the_team = holds_level(request, "view", sample)
    return on_the_team, can_open(plugin, request, sample)


def notes_plugin():
    """Declare a dataset plugin that hides private datasets behind a 404."""
    from fairdm.contrib.plugins.mixins import PrivateRecordNotFoundMixin
    from fairdm.plugins import Plugin
    from fairdm.views import FairDMTemplateView

    class DatasetNotes(PrivateRecordNotFoundMixin, Plugin, FairDMTemplateView): ...

    return DatasetNotes


def records_tab():
    """Read what the samples tab of a record sets."""
    from fairdm.contrib.collections.plugins import Samples

    return Samples.url_path, Samples.paginate_by, Samples.kind_label
