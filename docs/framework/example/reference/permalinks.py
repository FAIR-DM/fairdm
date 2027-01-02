"""Examples for the Permalinks reference page."""


def matches_pattern(sample):
    import re

    from fairdm.views.permalink import PORTAL_ID_PATTERN

    return bool(re.fullmatch(PORTAL_ID_PATTERN, sample.uuid))
    # True


def prefix_of_a_dataset():
    from fairdm.core.portal_ids import portal_id_prefix

    return portal_id_prefix("dataset.Dataset")
    # "d"


def follow_permalink(client, sample):
    from fairdm.views.permalink import get_permalink

    response = client.get(get_permalink(sample))
    return response.status_code, response.headers["Location"]
    # (302, "/samples/sMq3…/")


def build_links(sample, request):
    from fairdm.views.permalink import get_permalink

    path = get_permalink(sample)
    # "/sMq3…/"
    link = get_permalink(sample, request)
    # "https://portal.example.org/sMq3…/"
    return path, link
