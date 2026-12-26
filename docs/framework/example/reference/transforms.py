"""Examples for the transforms reference page."""


def read_nested_value():
    from fairdm.contrib.contributors.utils.transforms import BaseTransform

    data = {"person": {"names": [{"given": "Ada"}]}}
    return BaseTransform().dictget(data, ["person", "names", 0, "given"])  # "Ada"


def datacite_name_type(ada):
    from fairdm.contrib.contributors.utils.transforms import DataCiteTransform

    return DataCiteTransform().export(ada)["nameType"]  # "Personal"


def import_organization():
    from fairdm.contrib.contributors.utils.transforms import DataCiteTransform

    data = {"name": "Geological Survey", "nameType": "Organizational"}
    return DataCiteTransform().import_data(data)


def schema_org_type(survey):
    from fairdm.contrib.contributors.utils.transforms import SchemaOrgTransform

    return SchemaOrgTransform().export(survey)["@type"]  # "Organization"


def csl_json_author(ada):
    from fairdm.contrib.contributors.utils.transforms import CSLJSONTransform

    return CSLJSONTransform().export(ada)


def get_or_create_person():
    from fairdm.contrib.contributors.utils.transforms import ORCIDTransform

    return ORCIDTransform.get_or_create("0000-0002-1825-0097")


def get_or_create_organization():
    from fairdm.contrib.contributors.utils.transforms import RORTransform

    organization, created = RORTransform.get_or_create("https://ror.org/02mhbdp94")
    bare = RORTransform.clean_ror_id("https://ror.org/02mhbdp94")  # "02mhbdp94"
    return organization, created, bare


def csl_json_of(ada):
    from fairdm.contrib.contributors.utils.transforms import contributor_to_csljson

    return contributor_to_csljson(ada)
