import csv

from fairdm.contrib.contributors.services.registries import (
    Orcid,
    RegistryUnavailable,
)


def import_people(path):
    """Make a profile for each ORCID iD in a file, and say what happened to each."""
    orcid = Orcid()
    outcomes = []
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            orcid_id = row["orcid_id"].strip()
            try:
                record = orcid.fetch(orcid_id)
            except RegistryUnavailable:
                outcomes.append((orcid_id, "unavailable"))
                continue
            if record is None:
                outcomes.append((orcid_id, "not found"))
                continue
            outcome = "kept" if orcid.known(record) else "created"
            orcid.profile(record)
            outcomes.append((orcid_id, outcome))
    return outcomes
