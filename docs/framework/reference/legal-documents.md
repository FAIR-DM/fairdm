# Legal documents

A portal publishes a legal document, and people who are signed in are held at an agreement page until they accept it. FairDM installs django-mvp-compliance and wires it into every portal that calls `fairdm.setup()`.

Publishing a version of a document puts it in force at once.

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def publish_terms
:end-before: def terms_address
```

Every `MVP_COMPLIANCE_*` setting is in the [settings reference](../../portal-developers/reference/settings.md), and an addon extends the exempt addresses as the [accounts guide](../guides/accounts-and-profiles.md#legal-documents) shows.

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

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def terms_address
:end-before: def enforced_outstanding
```

## `Document`

`Document` is a named legal text. It holds no wording, which lives in its versions.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `name` | `CharField(100)` | Required | The name the document is known by. Unique |
| `slug` | `SlugField(100)` | Required | The segment of its address. Unique, lowercase, and not one of `Document.RESERVED_SLUGS`. It cannot change once a version is published |
| `kind` | `CharField` | `"agreed"` | `"agreed"` (people agree to it) or `"notice"` (people only read it, and nobody is asked to accept it) |
| `enforced` | `BooleanField` | `True` | Whether a person who has not accepted it is stopped until they do. It never applies to a notice |

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def publish_terms
:end-before: def terms_address
```

### `Document.RESERVED_SLUGS`

- **Type**: `set` of `str`.
- **Default**: `{"agreed", "agree", "data", "delete", "deleted"}`.
- **What it does**: Names a slug may not take, because the package already uses them as addresses under `/legal/`.
- **Accepts**: Read only. A document with one of these slugs fails validation.

### `Document.objects.in_force()`

- **Signature**: `in_force()`
- **What it does**: Finds the documents that have a version in force.
- **Returns**: A queryset of documents.

### `Document.objects.outstanding_for(user)`

- **Signature**: `outstanding_for(user)`
- **What it does**: Finds the documents whose version in force `user` has not accepted. A notice is never outstanding.
- **Returns**: A queryset of documents.

### `Document.objects.enforced_outstanding_for(user)`

- **Signature**: `enforced_outstanding_for(user)`
- **What it does**: Finds the outstanding documents that are enforced.
- **Returns**: A queryset of documents.

### `document.current`

- **Type**: Property.
- **What it does**: Gives the version in force.
- **Returns**: A `Version`, or `None`.

### `document.is_outstanding_for(user)`

- **Signature**: `is_outstanding_for(user)`
- **What it does**: Says whether the document is outstanding for `user`.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def enforced_outstanding
:end-before: def publish_refused
```

## `Version`

A version holds the wording of a document. A published version can never be edited, and a correction is a new version.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `document` | `ForeignKey` | Required | The document it belongs to, `related_name="versions"` |
| `markdown` | `TextField` | Required | The wording, in Markdown |
| `summary` | `TextField` | `""` | What changed, shown to a person asked to agree again |
| `status` | `CharField` | `"draft"` | `"draft"`, `"pending"`, `"current"` or `"superseded"`. A document has at most one `current` version |
| `number` | `CharField(20)` | `None` | The year and its place among that year's versions, such as `2026.1`. Assigned at publication. A draft has none |

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def publish_terms
:end-before: def terms_address
```

### `Version.publish`

- **Signature**: `publish(publisher=None)`
- **Default**: `publisher` is `None`.
- **What it does**: Makes a draft or pending version the version in force and supersedes the one that held it.
- **Accepts**: `publisher`, the person who publishes, which is kept on the version.
- **Raises**: `PublishError` before anything changes. Its message says which of four things went wrong.

| Message | When |
|---|---|
| This version has already been published. | The version is neither a draft nor pending |
| Publishing this would produce no output. | Its rendered output is empty |
| This version is no longer a draft. | Another process published it first |
| This says exactly what the version in force already says. | Its wording equals the version in force |

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def publish_refused
:end-before: def may_skip_agreement
```

## `AgreementMiddleware`

`AgreementMiddleware` redirects a signed-in person to `mvp_compliance:agree` when an enforced document is outstanding for them. A visitor is never held. It belongs after `AuthenticationMiddleware`.

A person who holds the `mvp_compliance.skip_agreement` permission is let through, and the permission is asked only once they are known to be outstanding. The pages that stay reachable are the agree page, every page of the package, `account_logout`, `logout`, `admin:logout`, paths under `STATIC_URL` and `MEDIA_URL`, and the exempt addresses. A `GET` or `HEAD`, and a boosted htmx link, carry the asked address as `next`. An htmx request that is not boosted gets a 200 with an `HX-Redirect` header.

### `MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS`

- **Type**: list of `str`.
- **Default**: FairDM sets `["/hijack/"]`.
- **What it does**: Keeps a path beneath an entry reachable. The path is read a segment at a time and compared with `request.path_info`.
- **Accepts**: A list of paths. `"/"` covers every address and an empty entry covers nothing. A string is refused as `mvp_compliance.E003`.

```{literalinclude} ../example/loans/exempt_urls.py
:language: python
:caption: loans/exempt_urls.py
```

### `MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS`

- **Type**: list of `str`.
- **Default**: `[]`.
- **What it does**: Lets the listed usernames through.
- **Accepts**: A list of usernames. A string is refused as `mvp_compliance.E003`.

### `MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL`

- **Type**: `int`.
- **Default**: `60`.
- **What it does**: Keeps a finding that nothing stops the person in the session for this many seconds.
- **Accepts**: A number of seconds. `0` keeps nothing. Anything else is refused as `mvp_compliance.E004`.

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

```{literalinclude} ../example/reference/legal_documents.py
:language: python
:caption: reference/legal_documents.py
:start-at: def may_skip_agreement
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
