"""The organizations a person is offered when they add where they work.

The results are the Contributors tab's organization picker with the person's own ORCID
record first and ROR's records last, each row leading to the step that asks for the
details of the affiliation.
"""

from urllib.parse import urlencode

from django.db.models import Q
from django.utils.translation import gettext as _

from fairdm.contrib.contributors.models import ContributorIdentifier, Organization
from fairdm.contrib.contributors.plugins.tab_base import affiliation_choices
from fairdm.contrib.contributors.plugins.tab_people import PORTAL_RESULTS
from fairdm.contrib.contributors.services.registries import (
    Orcid,
    RegistryUnavailable,
    Ror,
    count_search,
)
from fairdm.core.vocabularies import ROR

ROR_MIN_CHARACTERS = 3
"""The fewest characters typed before ROR is asked."""

ROR_ADDRESS = "https://ror.org/{}"


class AffiliationPicker:
    """Build the results of the organization picker for one person and one search.

    Args:
        person: The signed-in person adding an organization.
        query: What they typed, or an empty string.
        here: The address the rows' addresses extend, with a query already in it.
    """

    def __init__(self, person, query, here):
        self.person = person
        self.query = query.strip()
        self.here = here
        self.needle = self.query.lower()
        self.theirs, self.portal = affiliation_choices(person)
        self.own = [org for org, current in self.theirs]

    def address(self, **picked):
        """Return the address of the details step for a pick.

        Args:
            **picked: What the pick carries, such as ``org`` or ``ror``.
        """
        return self.here + "&" + urlencode({"stage": "details", **picked})

    @staticmethod
    def initials_of(name):
        """Return the three letters an organization's avatar shows.

        Args:
            name: The organization's name.
        """
        return Organization(name=name).get_initials()[:3]

    @staticmethod
    def held_rors(organizations):
        """Return the bare ROR IDs the given organizations hold.

        Args:
            organizations: The organizations, or their primary keys.
        """
        values = ContributorIdentifier.objects.filter(
            type_id=ROR, related__in=organizations
        ).values_list("value", flat=True)
        return {Ror().identifier_in(value) for value in values} - {None}

    def who(self, entry):
        """Return what the address of an ORCID entry carries to name its organization.

        Args:
            entry: A row of ``Orcid.affiliations``.

        Returns:
            The ROR ID when the entry has one, else the portal organization of that
            name when there is one, else the name to add the organization by.
        """
        if entry["ror"]:
            return {"ror": entry["ror"]}
        held = (
            Organization.objects.filter(name__iexact=entry["name"])
            .order_by("pk")
            .first()
        )
        return {"org": held.uuid} if held else {"org_name": entry["name"]}

    def orcid_rows(self):
        """Return the organizations on the person's ORCID record that they do not have.

        Returns:
            One dictionary for each, as ``Orcid.affiliations`` gives it with
            ``initials`` and ``url``; the address carries the start, end and
            department the record holds. Empty when the person holds no valid
            ORCID iD.
        """
        identifier = self.person.orcid()
        orcid_id = Orcid().identifier_in(identifier.value) if identifier else None
        if not orcid_id:
            return []
        held = self.held_rors(self.own)
        names = {org.name.lower() for org in self.own}
        rows = []
        for entry in Orcid().affiliations(orcid_id):
            if (
                self.needle not in entry["name"].lower()
                or entry["ror"] in held
                or entry["name"].lower() in names
            ):
                continue
            who = self.who(entry)
            picked = {
                **who,
                "start": entry["start"],
                "end": entry["end"],
                "department": entry["department"],
            }
            rows.append(
                {
                    **entry,
                    "initials": self.initials_of(entry["name"]),
                    "url": self.address(**picked),
                }
            )
        return rows

    def portal_rows(self, orcid):
        """Return the portal's organizations the person does not have, narrowed by the
        typed name or another name.

        Args:
            orcid: The ORCID group's rows, whose organizations are left out.

        Returns:
            A list of ``(organization, address)``, at most ``PORTAL_RESULTS``.
        """
        found = self.portal
        held = [entry["ror"] for entry in orcid if entry["ror"]]
        held += [ROR_ADDRESS.format(ror) for ror in held]
        if held:
            found = found.exclude(identifiers__type_id=ROR, identifiers__value__in=held)
        if self.query:
            found = found.filter(
                Q(name__icontains=self.query)
                | Q(alternative_names__icontains=self.query)
            )
        named = {entry["name"].lower() for entry in orcid}
        found = [
            org for org in found[: PORTAL_RESULTS * 4] if org.name.lower() not in named
        ]
        return [(org, self.address(org=org.uuid)) for org in found[:PORTAL_RESULTS]]

    def ror_rows(self, orcid):
        """Return what ROR finds under the typed name that the portal does not hold.

        Args:
            orcid: The ORCID group's rows, whose organizations are left out.

        Returns:
            ``(rows, unavailable)``: a dictionary for each record with ``name``,
            ``initials``, ``detail`` and ``url``, and whether ROR could not be asked.
        """
        if len(self.query) < ROR_MIN_CHARACTERS:
            return [], False
        try:
            count_search(self.person)
            records = Ror().search(self.query)["results"]
        except RegistryUnavailable:
            return [], True
        ids = {Ror().identifier_in(record["id"]): record for record in records}
        known = ContributorIdentifier.objects.filter(
            type_id=ROR,
            value__in=list(ids) + [ROR_ADDRESS.format(ror) for ror in ids],
        ).values_list("value", flat=True)
        left = set(ids) - {Ror().identifier_in(value) for value in known}
        left -= {entry["ror"] for entry in orcid}
        return [
            {
                "name": record["name"],
                "initials": self.initials_of(record["name"]),
                "detail": record["detail"],
                "url": self.address(ror=ror),
            }
            for ror, record in ids.items()
            if ror in left
        ], False

    def context(self):
        """Return the context of ``affiliation_results.html`` for the search.

        Returns:
            ``query``, ``orcid`` and ``orcid_label``, ``others`` (pairs of an
            organization and its address), ``ror``, ``ror_unavailable``,
            ``pick_icon`` and, when the typed name is one no listed organization
            carries, ``new_row``.
        """
        orcid = self.orcid_rows()
        others = self.portal_rows(orcid)
        ror, unavailable = self.ror_rows(orcid)
        context = {
            "query": self.query,
            "orcid": orcid,
            "orcid_label": _("From your ORCID record"),
            "others": others,
            "ror": ror,
            "ror_unavailable": unavailable,
            "pick_icon": "plus",
        }
        shown = [entry["name"] for entry in orcid] + [org.name for org, url in others]
        shown += [row["name"] for row in ror]
        shown += [org.name for org in self.own]
        if (
            len(self.query) > 1
            and self.needle not in {name.lower() for name in shown}
            and not Organization.objects.filter(name__iexact=self.query).exists()
        ):
            context["new_row"] = {
                "name": self.query,
                "initials": self.initials_of(self.query),
                "organization": True,
                "detail": _(
                    "Not in the portal or ROR. Add it by name, such as a research "
                    "group."
                ),
                "url": self.address(org_name=self.query),
            }
        return context


def affiliation_results(person, query, here):
    """Return the context of the organization picker's results.

    Args:
        person: The signed-in person adding an organization.
        query: What they typed in the search, or an empty string.
        here: The address of the step with a query in it, which each row's address
            extends.

    Returns:
        The context of ``affiliation_results.html``; see
        :meth:`AffiliationPicker.context`.
    """
    return AffiliationPicker(person, query, here).context()
