"""Examples for the ORCID and ROR lookups reference page."""


def find_and_make_profiles():
    from fairdm.contrib.contributors.services.registries import Orcid, Ror

    found = Orcid().search("Byron", affiliation="Geological Survey")
    person = Orcid().profile(found["results"][0])
    organization = Ror().profile(Ror().fetch("02mhbdp94"))
    return person, organization


def orcid_id_in_address():
    from fairdm.contrib.contributors.services.registries import Orcid

    return Orcid().identifier_in("https://orcid.org/0000-0002-1825-0097")


def resolve_grid_id():
    from fairdm.contrib.contributors.services.registries import Ror

    return Ror().resolve("GRID", "grid.10894.34")


def limits():
    from fairdm.contrib.contributors.services.registries import (
        RESULTS_SHOWN,
        SEARCHES_PER_MINUTE,
    )

    return RESULTS_SHOWN, SEARCHES_PER_MINUTE  # (10, 60)


def count_a_search(ada):
    from fairdm.contrib.contributors.services.registries import count_search

    count_search(ada)


def fetch_or_none(identifier):
    from fairdm.contrib.contributors.services.registries import (
        RegistryUnavailable,
        Ror,
    )

    try:
        return Ror().fetch(identifier)
    except RegistryUnavailable:
        return None
