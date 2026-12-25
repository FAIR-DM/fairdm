# Legal documents

FairDM installs [django-mvp-compliance](https://github.com/django-mvp/django-mvp-compliance) and wires it into every portal that calls `fairdm.setup()`, so a portal can publish a legal document and hold signed-in people at an agreement page until they accept it. This page lists what the wiring adds and what the package exposes to code.

```python
from mvp_compliance.models import Document

terms = Document.objects.create(name="Terms of use", slug="terms-of-use")
terms.versions.create(markdown="# Terms of use\n\nLoans are returned within 30 days.").publish()
```

The [accounts guide](../guides/accounts-and-profiles.md#legal-documents) teaches how the check holds a person and how an addon extends the exempt addresses. [Legal agreements](../../administrators/explanation/legal-agreements.md) explains who is asked, and [Settings](../../portal-developers/reference/settings.md) lists every `MVP_COMPLIANCE_*` setting.

## What FairDM wires

| Where | What |
|---|---|
| `INSTALLED_APPS` | `mvp_compliance` |
| `MIDDLEWARE` | `mvp_compliance.middleware.AgreementMiddleware` |
| `fairdm.conf.urls` | `mvp_compliance.urls` under `legal/` |
| `MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS` | `["/hijack/"]` |
| Account Center menu | The package's **Privacy** group: **Agreements**, and **Your data** and **Delete account** while the portal declares them |

FairDM ships no documents. Until a portal publishes one, there are no document pages under `/legal/` and the check asks nobody.

## URL names

All sit in the `mvp_compliance` namespace, under `/legal/`.

| URL name | Address | Who may open it | What it shows |
|---|---|---|---|
| `agree` | `/legal/agree/` | Signed-in people | The documents outstanding for the person, each with a toggle. Takes a `next` address to go on to |
| `agreed` | `/legal/agreed/` | Signed-in people | The versions the person accepted |
| `account-deleted` | `/legal/deleted/` | | The page shown after an account is deleted |
| `personal-data` | `/legal/data/` | | The page a person downloads their data from. Mounted only while `MVP_COMPLIANCE_PERSONAL_DATA` is set, an empty list included |
| `delete-account` | `/legal/delete/` | | The page that deletes an account. Mounted only while every declared kind of personal data says how it is deleted |
| `comparison` | `/legal/<slug>/compare/` | Everyone | Two published versions of a document side by side |
| `document` | `/legal/<slug>/` | Everyone | A document in the version in force. `?version=<number>` shows any published version |

The document page answers 404, to a signed-in person as to a visitor, for a slug that names no document, a document with nothing published and a `?version=` value that names no published version. The `agreed` page answers 404 in a portal whose URL configuration has no `account-center` name.

```python
from django.urls import reverse

reverse("mvp_compliance:document", args=["terms-of-use"])  # "/legal/terms-of-use/"
```

## Document

`Document` is a named legal text. It holds no wording, which lives in its versions.

| Field | Type | Default | What it does |
|---|---|---|---|
| `name` | `CharField(100)` | Required | The name the document is known by. Unique |
| `slug` | `SlugField(100)` | Required | The segment of its address. Unique, lowercase, and not one of `Document.RESERVED_SLUGS`. It cannot change once a version is published |
| `kind` | `CharField` | `"agreed"` | `"agreed"` (people agree to it) or `"notice"` (people only read it, and nobody is asked to accept it) |
| `enforced` | `BooleanField` | `True` | Whether a person who has not accepted it is stopped until they do. It never applies to a notice |

`Document.RESERVED_SLUGS` is `{"agreed", "agree", "data", "delete", "deleted"}`.

| Query | Returns |
|---|---|
| `Document.objects.in_force()` | The documents that have a version in force |
| `Document.objects.outstanding_for(user)` | The documents whose version in force `user` has not accepted. A notice is never outstanding |
| `Document.objects.enforced_outstanding_for(user)` | The outstanding documents that are enforced |
| `document.current` | The version in force, or `None` |
| `document.is_outstanding_for(user)` | `True` when the document is outstanding for `user` |

```python
Document.objects.enforced_outstanding_for(ada)
```

## Version

A version holds the wording of a document. A published version can never be edited, and a correction is a new version.

| Field | Type | Default | What it does |
|---|---|---|---|
| `document` | `ForeignKey` | Required | The document it belongs to, `related_name="versions"` |
| `markdown` | `TextField` | Required | The wording, in Markdown |
| `summary` | `TextField` | `""` | What changed, shown to a person asked to agree again |
| `status` | `CharField` | `"draft"` | `"draft"`, `"pending"`, `"current"` or `"superseded"`. A document has at most one `current` version |
| `number` | `CharField(20)` | `None` | The year and its place among that year's versions, such as `2026.1`. Assigned at publication. A draft has none |

### publish

`Version.publish(publisher=None)` makes a draft or pending version the version in force and supersedes the one that held it. `publisher` is kept on the version. Raises `PublishError` before changing anything:

| Message | When |
|---|---|
| This version has already been published. | The version is neither a draft nor pending |
| Publishing this would produce no output. | Its rendered output is empty |
| This version is no longer a draft. | Another process published it first |
| This says exactly what the version in force already says. | Its wording equals the version in force |

```python
from mvp_compliance.exceptions import PublishError

try:
    version.publish(publisher=editor)
except PublishError as refused:
    message = str(refused)
```

## AgreementMiddleware

`AgreementMiddleware` redirects a signed-in person to `mvp_compliance:agree` when an enforced document is outstanding for them. A visitor is never held. It belongs after `AuthenticationMiddleware`.

| Setting | Default | What it does |
|---|---|---|
| `MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS` | FairDM sets `["/hijack/"]` | A path beneath an entry, read a segment at a time and compared with `request.path_info`, stays reachable. `"/"` covers every address and an empty entry covers nothing |
| `MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS` | `[]` | Usernames let through |
| `MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL` | `60` | Seconds a finding that nothing stops the person is kept in the session. `0` keeps nothing |

A person who holds the `mvp_compliance.skip_agreement` permission is let through, and the permission is asked only once they are known to be outstanding. The pages that stay reachable are the agree page, every page of the package, `account_logout`, `logout`, `admin:logout`, paths under `STATIC_URL` and `MEDIA_URL`, and the exempt addresses. A `GET` or `HEAD`, and a boosted htmx link, carry the asked address as `next`. An htmx request that is not boosted gets a 200 with an `HX-Redirect` header.

```python
MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS = [
    *MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS,
    "/loan-policy/",
]
```

## Permissions

All belong to the `mvp_compliance` app.

| Permission | What it allows |
|---|---|
| `add_document`, `change_document` | Writing documents in the administration |
| `add_version`, `change_version` | Writing draft versions |
| `publish_version` | Publishing a version, which puts it in force at once |
| `publish_translation` | Putting a translation of a version live |
| `skip_agreement` | Going on without accepting the enforced documents. Superusers are never stopped |
| `produce_disclosure` | Producing everything held about a person |

None of the four [portal roles](portal-roles.md) holds these.

```python
user.has_perm("mvp_compliance.skip_agreement")
```

## System checks

The checks run only when `AgreementMiddleware` is in `MIDDLEWARE`, except E005 to E009, which run only while `MVP_COMPLIANCE_PERSONAL_DATA` is set.

| ID | Severity | It reports |
|---|---|---|
| `mvp_compliance.E001` | Error | The agree page has no address, because `mvp_compliance.urls` is not mounted |
| `mvp_compliance.E002` | Error | Nothing that identifies the signed-in user, a subclass of `AuthenticationMiddleware`, comes before `AgreementMiddleware` |
| `mvp_compliance.E003` | Error | `MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS` or `MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS` is a string where a list is needed |
| `mvp_compliance.E004` | Error | `MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL` is not a number |
| `mvp_compliance.E005` | Error | `MVP_COMPLIANCE_PERSONAL_DATA` is not a list |
| `mvp_compliance.E006` | Error | An entry does not name a `PersonalData` subclass, or two kinds share a key |
| `mvp_compliance.E007` | Error | A kind lists a field its model lacks |
| `mvp_compliance.E008` | Error | `allauth.account` is not installed, or allauth's account middleware is not listed |
| `mvp_compliance.E009` | Error | One kind says how its records are erased and another does not, or an `erasure` is neither `PersonalData.DELETE` nor `PersonalData.WITH_ACCOUNT` |
