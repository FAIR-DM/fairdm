# ROR

The Research Organization Registry gives every research organization in the world an identifier.
A portal uses it so that "GFZ", "GFZ Potsdam" and "Helmholtz Centre for Geosciences" are one
organization, not three.

## Finding an organization

When you credit an organization on a record or add an affiliation, you can search ROR by name or
ROR ID. An organization that is not yet in the portal gets a profile with its name and ROR ID.
The portal never matches an organization by name alone, so two organizations with similar names
stay apart.

## Keeping profiles current

A profile linked to ROR is refreshed from the ROR record on a background worker, the same way
people are refreshed from [ORCID](orcid.md). An ORCID record often names an employer by a Funder
Registry or GRID ID rather than a ROR ID. The portal asks ROR for the matching ROR ID, so the
employer lands on the right organization.
