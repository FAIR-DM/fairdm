# WithheldProfile

A person who asks not to be named keeps their credits and loses their name.

{py:class}`~fairdm.contributors.models.WithheldProfile` keeps the name and personal details of that person. The person's own row holds only a placeholder, so everything that reads a person gives the placeholder. Every page, list, search, citation, API response and metadata export reads the placeholder. Only the service that restores a name reads `details`. The merge, claiming and matching code and the sync task check only whether a row exists, and the admin lists the rows and never shows `details`. A person credited on sediment samples stays credited on them under the placeholder. The guide to [contributors and credit](../guides/contributors-and-credit.md) teaches when a name is withheld, and [ADR 0052](../../adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md) records why the details move.

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def withhold_a_name(
:end-before: def read_the_kept_details(
```

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `person` | `OneToOneField` to the user model, `CASCADE`, reverse accessor `withheld` | None, required | No, no | The person whose name and details are withheld. |
| `details` | `JSONField` | `{}` | No, no | The values the profile held before they were withheld. They name the person, so they are never shown. |
| `withheld_by` | `ForeignKey` to the user model, `SET_NULL`, no reverse accessor | `None` | Yes, yes | The person who decided to withhold the name. |
| `added` | `DateTimeField(auto_now_add=True)` | Set on creation | No, no | The date and time this record was added to the database. |
| `modified` | `DateTimeField(auto_now=True)` | Set on every save | No, no | The date and time this record was last modified. |

`Meta` names the model "withheld profile". `__str__()` returns the placeholder name and never the details. `Withholding` writes `details` with these keys.

| Key | Holds |
|---|---|
| `name` | The preferred name |
| `first_name`, `last_name` | The given and family names |
| `alternative_names` | The list of other names |
| `profile` | The biography |
| `links` | The list of links |
| `image` | Empty once the photo file is deleted. A restore never brings the photo back |
| `synced_data` | The record fetched from ORCID or ROR |
| `identifiers` | A list of `{"type", "value"}` entries, one per personal identifier |
| `affiliations` | A list with one entry per affiliation: `organization` (its primary key), `type`, `is_primary`, `start_date` and `end_date` (ISO text or `null`) and `department` |

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def read_the_kept_details(
:end-before: def withhold(
```

## Withholding

`Withholding(person)` is the one place names are withheld and restored. The credits, the email and the account state are untouched.

### `WITHHELD_NAME`

- **Type**: A translatable string.
- **Default**: "Name withheld".
- **What it does**: Is the placeholder every reader of a withheld person gives.

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def placeholder_name(
```

### {py:meth}`~fairdm.contributors.services.withholding.Withholding.withhold`

- **Signature**: `withhold(by)`
- **What it does**: In one transaction, locks the person, copies the details into a `WithheldProfile`, deletes the person's `ContributorIdentifier` rows and `Affiliation` rows, empties the names, biography, links, image reference and synced data, and sets `name` to `WITHHELD_NAME`. The photo file and its thumbnails are deleted from storage once the change is saved, so nothing public serves them, and a restore cannot bring the photo back.
- **Accepts**: `by`, the person who decides, or `None`.
- **Returns**: The `WithheldProfile`.
- **Raises**: `WithholdingRefused`, changing nothing, with "This profile's name is already withheld." when the name is already withheld, and with "Somebody can sign in to this profile, so its name cannot be withheld." when `Person.can_sign_in()` is true.

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def withhold(
:end-before: def restore(
```

### {py:meth}`~fairdm.contributors.services.withholding.Withholding.restore`

- **Signature**: `restore()`
- **What it does**: Copies the details back, recreates the identifiers and the affiliations and deletes the `WithheldProfile`. Recreating an identifier queues a sync, as any new identifier does. An organization the person already belongs to keeps the affiliation it has, an organization deleted since is left out, and a restored affiliation is primary only when the person has no other primary one.
- **Returns**: The `Person`.
- **Raises**: `WithholdingRefused`, changing nothing, with "This profile's name is not withheld." when the name is not withheld, and with "An identifier of this profile is now held by another profile, so its name cannot be restored." when an identifier's value is now held by another profile or the person holds one of its type, and with "The details of this profile were erased, so its name cannot be restored." after `erase`.

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def restore(
:end-before: def refused(
```

### {py:meth}`~fairdm.contributors.services.withholding.Withholding.erase`

- **Signature**: `erase(by=None)`
- **What it does**: In one transaction, locks the person, deletes the photo file the kept details still name, empties `details`, empties the `email` of the person's invitations, deletes the person's sign-in addresses and clears the person's `email`. The profile keeps the placeholder name and its credits, the `WithheldProfile` row stays so the name still counts as withheld, and the name can no longer be restored. With `by`, it sends `AccountCare.ERASED` through `AccountCare.record` inside the transaction, so the activity history names who erased whom, and a failure to record undoes the erase. The admin offers it as the action **Erase the kept details and email of the selected profiles** on the withheld profiles, to a superuser and to a holder of the Community Manager or Portal Administrator role. It asks for confirmation first and writes an entry in the admin history. The action follows `Person.may_be_cared_for_by`: a holder of those roles may not erase for a superuser, another role holder or themselves, and each such profile is skipped and named in the message.
- **Accepts**: `by`, the person who erases, or `None`.
- **Raises**: `WithholdingRefused`, changing nothing, with "This profile's name is not withheld." when the name is not withheld, and `AccountCareNotRecorded` when `by` is given and the act could not be recorded.

### {py:func}`~fairdm.contributors.services.withholding.delete_photo`

- **Signature**: `delete_photo(name)`
- **What it does**: Once the surrounding transaction commits, deletes the thumbnails made from the photo called `name` and then the photo file itself. `withhold` and `erase` use it, so a change that rolls back deletes nothing.
- **Accepts**: `name`, the photo's name in the image field's storage.

### {py:class}`~fairdm.contributors.services.withholding.WithholdingRefused`

- **Signature**: `WithholdingRefused`, an `Exception`.
- **What it does**: Carries the sentence the person reads, in their language, as its message.

```{literalinclude} ../example/reference/withheld_profile.py
:language: python
:caption: reference/withheld_profile.py
:start-at: def refused(
:end-before: def placeholder_name(
```

:::{admonition} A withheld profile cannot be merged or joined
:class: note
[`join_profile` and `merge_persons`](profile-claiming.md) refuse a profile whose name is withheld, so its kept details are never deleted with the profile or copied into another person's other names. `find_duplicate_candidates`, which matches names by the rule that offers profiles to claim, leaves it out, because every withheld profile shares one name. The ORCID and ROR sync task reads the contributor again under a row lock and returns `False` without saving when the identifier it fetched for no longer exists, so a sync already running cannot write a withheld name back.
:::
