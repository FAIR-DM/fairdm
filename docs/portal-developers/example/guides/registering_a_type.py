"""The code the registering a type guide shows, one group for each of its sections.

Each group's imports sit directly above it, so the guide can show a group with them.
"""
# ruff: noqa: E402 - each group of the guide starts with its own imports

from fairdm.db.indexes import trigram_index

#: The index a search over core numbers reads. List it in the model's `Meta.indexes`.
CORE_NUMBER_INDEX = trigram_index("core_number", "sediment_core_trgm_idx")


from sediments.models import SedimentSample

from fairdm.registry import registry


def sediment_sample_listing():
    """The table the sediment sample listing draws, and its columns."""
    config = registry.get_for_model(SedimentSample)
    table = config.get_table_class()
    columns = config.resolve_fields("table")
    # ["name", "core_number", "depth", "texture", "dataset"]
    return table, columns
