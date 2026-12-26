"""Examples for the registry reference page."""


def import_the_registry_names():
    from fairdm.registry import FairDMRegistry, register, registry

    return FairDMRegistry, register, registry


def register_with_the_decorator(sediment_sample):
    import fairdm
    from fairdm.registry import SampleConfig

    @fairdm.register
    class SedimentSampleConfig(SampleConfig):
        model = sediment_sample

    return SedimentSampleConfig


def register_by_hand(registry, sediment_sample):
    from sediments.config import SedimentSampleConfig

    registry.register(sediment_sample, SedimentSampleConfig)


def register_the_admin_and_read_the_config(registry, sediment_sample):
    config = registry.get_config(sediment_sample)
    registry.register_admin(sediment_sample, config)
    return config


def find_a_type(registry):
    config = registry.get_for_model("sediments.sedimentsample")
    return config.model  # <class 'sediments.models.SedimentSample'>


def ask_whether_a_type_is_registered(registry):
    return registry.is_registered("sediments.sedimentsample")  # True


def list_the_types(registry):
    samples = registry.samples  # a list of model classes, SedimentSample among them
    configs = registry.get_all_configs()
    return samples, configs


def catch_a_missing_type(registry):
    from loans.models import Loan

    from fairdm.registry.exceptions import NotRegisteredError

    try:
        registry.get_for_model(Loan)
    except NotRegisteredError:
        return "Loan is not a registered type"
    return "Loan is registered"
