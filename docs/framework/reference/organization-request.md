# OrganizationRequest

`OrganizationRequest` is a person's request to manage an organization, kept while it waits and after it is decided. Requests are ordered newest first.

## Import

Import `OrganizationRequest` from `fairdm.contrib.contributors.models`.

## Fields

`OrganizationRequest` has no admin listing.

| Field | Type | Default | Meaning | Valid values |
|---|---|---|---|---|
| `person` | `ForeignKey` to the user model | Required | The person asking. Reverse accessor `organization_requests`. Deleting the person deletes the request | A person |
| `organization` | `ForeignKey` to `Organization` | Required | The organization asked for. Reverse accessor `manage_requests`. Deleting the organization deletes the request | An organization |
| `evidence` | `CharField` | Required | What the person gives as proof | A value of `OrganizationRequest.Evidence`: `email-domain` or `word` |
| `evidence_detail` | `CharField` | Empty | The email address given as proof, empty for a word | Text, 255 characters at most |
| `goes_to` | `CharField` | Required | Who decides the request | A value of `OrganizationRequest.GoesTo`: `managers`, `community` or `domain` |
| `position` | `CharField` | Empty | The person's role at the organization | Text, 255 characters at most |
| `note` | `TextField` | Empty | What the person adds for whoever decides | Text |
| `status` | `CharField` | `pending` | Where the request stands | A value of `OrganizationRequest.Status`: `pending`, `approved` or `declined` |
| `added` | `DateTimeField` | Set once, on creation | When the request was made. Requests are ordered by it | Not set by hand |
| `modified` | `DateTimeField` | Set on every save | When the request was last saved | Not set by hand |
| `decided_by` | `ForeignKey` to the user model | `None` | Who decided the request. Deleting that person leaves it empty. No reverse accessor | A person or `None` |
| `decided` | `DateTimeField` | `None` | When it was decided | A date and time or `None` |
| `decision_note` | `TextField` | Empty | What the decider adds for the person | Text |

## Constraints

A person has at most one pending request for an organization: a `UniqueConstraint` on `person` and `organization` applies only while `status` is `pending`, so a decided request never blocks a new one. One index on `organization`, `status` and `goes_to` serves the lookup of an organization's waiting requests by who decides them.
