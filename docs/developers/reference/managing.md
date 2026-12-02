# Managing

This page lists `Managing`, the one place that decides who manages an organization, and the results it returns. It does not cover the `Affiliation` and `OrganizationRequest` models, which are in [Contributor models](contributor-models.md), or how a person's email address at an organization is found, which is in [Affiliating](affiliating.md).

## The Managing class

`Managing(organization, by=None)` is in `fairdm.contrib.contributors.services.managing`. `organization` is the organization and `by` the person acting, none when nobody acts. A refusal is a `ManagingRefused`, an exception whose message is the sentence the person reads, so a page can show it as it is. Every method that writes locks the organization's row in a transaction and reads the route again inside it, so two people acting together get one answer, and a database constraint that stops a write is a refusal as well.

| Method | Returns | What it does |
|---|---|---|
| `route_for(person)` | `Route` | Says where the person's wish to manage the organization goes. It does not change anything |
| `take_control(person, position='', note='')` | `OrganizationRequest` | Follows the route: makes the person the owner or records a waiting request. Raises `ManagingRefused`, saving nothing, when the person already manages the organization or already has a request waiting for it |
| `people_waiting()` | `Waiting` | Returns what waits for the organization's managers to decide |
| `has_waiting_request(person)` | `bool` | True when the person has a waiting request to manage the organization |

## The route

`route_for` decides by the first line that fits:

| `kind` | When |
|---|---|
| `manager` | The person has a current owner or administrator affiliation. An ended one does not count |
| `managers` | The organization has managers. The person's `email` is carried as evidence and never decides |
| `domain` | Nobody manages the organization and the person has a verified address at one of its domains |
| `community` | None of the above |

`Route` is a named tuple of `kind`, `email` (the person's first verified address at the organization's domains, or `None`) and `managers` (the organization's current owner and administrator affiliations, from `AffiliationQuerySet.managers()`). The address is found by `Affiliating.confirmed_email_at`, so the domains are those of `Organization.domains()`.

## Taking control

`take_control` follows the route:

- `domain`: the person becomes the owner. An existing affiliation of any type or state is raised, its end date cleared and the higher of its type and owner kept, and none is added. The request is recorded as approved, with the evidence `email-domain`, the address as its detail, `goes_to` `domain`, and decided now by the person.
- `managers` and `community`: a waiting request is recorded, with the evidence `email-domain` and the address when the person has one and `word` otherwise. `goes_to` is `managers` or `community`, and the position and note are kept. No affiliation changes.
- `manager`: refused.

```python
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused

managing = Managing(organization, by=person)
try:
    request = managing.take_control(person, position="Librarian")
except ManagingRefused as refused:
    message = str(refused)
```

## What waits

`people_waiting()` returns a `Waiting` named tuple: `affiliations`, the organization's current pending affiliations, and `requests`, its waiting requests that go to the managers, each oldest first. Its `count` property is both together.
