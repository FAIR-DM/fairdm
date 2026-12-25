# OrganizationRequest

{py:class}`~fairdm.contrib.contributors.models.OrganizationRequest` is one person's request to manage one organization. It waits until the people it goes to decide it and stays afterwards as the record of what was decided.

```python
from fairdm.contrib.contributors.models import Organization, OrganizationRequest, Person

OrganizationRequest.objects.create(
    person=Person.objects.get(name="Ada Lovelace"),
    organization=Organization.objects.get(name="GFZ Helmholtz Centre"),
    evidence=OrganizationRequest.Evidence.WORD,
    goes_to=OrganizationRequest.GoesTo.MANAGERS,
)
```

The row holds only the request. Creating, routing and deciding it are done by the [managing service](managing.md) and shown to reviewers through [review requests](review-requests.md). The model has no admin listing. The guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches the whole flow.

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `person` | `ForeignKey` to the user model, `CASCADE`, reverse accessor `organization_requests` | None, required | No, no | The person who asks to manage the organization. |
| `organization` | `ForeignKey` to `Organization`, `CASCADE`, reverse accessor `manage_requests` | None, required | No, no | The organization the person asks to manage. |
| `evidence` | `CharField(max_length=16)`, choices `Evidence` | None, required | No, no | What the person gives as proof that they should manage it. |
| `evidence_detail` | `CharField(max_length=255)` | `""` | No, yes | The email address the person gives as proof, empty for a word. |
| `goes_to` | `CharField(max_length=16)`, choices `GoesTo` | None, required | No, no | Who decides the request. |
| `position` | `CharField(max_length=255)` | `""` | No, yes | The person's role at the organization. |
| `note` | `TextField` | `""` | No, yes | What the person adds for whoever decides the request. |
| `status` | `CharField(max_length=16)`, choices `Status` | `pending` | No, no | Whether the request waits, is approved or is declined. |
| `decided_by` | `ForeignKey` to the user model, `SET_NULL`, no reverse accessor | `None` | Yes, yes | The person who decided the request. |
| `decided` | `DateTimeField` | `None` | Yes, yes | When the request was decided. |
| `decision_note` | `TextField` | `""` | No, yes | What the person who decided adds for the person who asked. |
| `added` | `DateTimeField(auto_now_add=True)` | Set on creation | No, no | The date and time this record was added to the database. |
| `modified` | `DateTimeField(auto_now=True)` | Set on every save | No, no | The date and time this record was last modified. |

`Meta` names the model "organization request" and orders rows by `-added`, newest first. `__str__()` returns the person and the organization joined by ` - `.

```python
from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
ada.organization_requests.filter(status="pending")
```

## Choices

Each is a `TextChoices` nested in the model.

| Class | Value | Label |
|---|---|---|
| `Evidence` | `email-domain` | An email address at the organization |
| `Evidence` | `word` | My word |
| `GoesTo` | `managers` | The organization's managers |
| `GoesTo` | `community` | The community |
| `GoesTo` | `domain` | The owner of the email domain |
| `Status` | `pending` | Pending |
| `Status` | `approved` | Approved |
| `Status` | `declined` | Declined |

```python
from fairdm.contrib.contributors.models import OrganizationRequest

OrganizationRequest.Status.PENDING.value  # "pending"
OrganizationRequest.GoesTo.DOMAIN.label  # "The owner of the email domain"
```

## Constraints and index

| Name | Rule |
|---|---|
| `unique_pending_request_per_person_and_organization` | A person has at most one request for an organization while its `status` is `pending`. A decided request never blocks a new one |
| `orgrequest_org_status_goes_idx` | An index on `organization`, `status` and `goes_to`, for the lookup of an organization's waiting requests by who decides them |

A second pending request for the same pair raises an `IntegrityError`.

## Manager

`OrganizationRequest.objects` is an {py:class}`~fairdm.contrib.contributors.managers.OrganizationRequestManager`.

| Method | Takes | Returns | What it does |
|---|---|---|---|
| {py:meth}`waiting_for(decider) <fairdm.contrib.contributors.managers.OrganizationRequestManager.waiting_for>` | `decider`, a value of `GoesTo` | Queryset | The pending requests that go to that decider, oldest first, with `person` and `organization` fetched |

```python
from fairdm.contrib.contributors.models import OrganizationRequest

OrganizationRequest.objects.waiting_for(OrganizationRequest.GoesTo.MANAGERS)
```
