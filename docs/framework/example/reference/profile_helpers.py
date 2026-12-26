"""Examples for the Profile helpers reference page."""


def link_host():
    from fairdm.contrib.contributors.profiles import link_host

    return (
        link_host("https://www.github.com/someone"),  # "github.com"
        link_host("mailto:ada"),  # "mailto:ada"
    )


def language_names():
    from fairdm.contrib.contributors.profiles import language_names

    return language_names(["en", "de", "xx"])  # ["English", "German", "xx"]


def ranked_shares():
    from fairdm.contrib.contributors.profiles import ranked_shares

    return ranked_shares({"Collector": 4, "Preparer": 2})
    # [{"label": "Collector", "count": 4, "percent": 100},
    #  {"label": "Preparer", "count": 2, "percent": 50}]


def fill_slots():
    from fairdm.contrib.contributors.profiles import fill_slots

    reserved = fill_slots(list(range(12)), 10, reserve=True)
    # {"shown": [0, 1, 2, 3, 4, 5, 6, 7, 8], "more": 3, "total": 12}
    plain = fill_slots(list(range(12)), 10)
    # {"shown": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], "more": 2, "total": 12}
    return reserved, plain


def active_then_recent():
    from fairdm.contrib.contributors.profiles import active_then_recent

    loans = [
        {"sample": "C-12", "returned": 1, "open": True},
        {"sample": "C-13", "returned": 3, "open": False},
        {"sample": "C-14", "returned": 2, "open": True},
    ]
    ordered = active_then_recent(
        loans, lambda loan: loan["returned"], lambda loan: loan["open"]
    )
    return [loan["sample"] for loan in ordered]  # ["C-14", "C-12", "C-13"]


def checklist():
    from fairdm.contrib.contributors.profiles import checklist

    return checklist(
        [{"label": "Photo", "done": True}, {"label": "Biography", "done": False}]
    )
    # {"items": [...], "done": 1, "total": 2, "ready": False}
