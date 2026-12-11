# WithheldProfile

`WithheldProfile` holds the name and personal details of a person who asked not to be named.

## Import

Import `WithheldProfile` from `fairdm.contrib.contributors.models`.

## Who reads it

The person's own row keeps only the placeholder name, so every reader of a person, whether a page, a list, a search, a citation, the API or a metadata export, gives the placeholder. Nothing on a page, in the API or in an export reads this model. The admin lists it and never shows `details`.

## Fields

| Field | Type | Default | Meaning | Valid values |
|---|---|---|---|---|
| `person` | `OneToOneField` to the user model | Required | The person whose details are withheld. Reverse accessor `withheld`. Deleting the person deletes the record | A person |
| `details` | `JSONField` | Empty dict | What the profile held: `name`, `first_name`, `last_name`, `alternative_names`, `profile`, `links`, `image` (the file name), `synced_data` and `identifiers` (a list of `type` and `value`) | Written by `Withholding` |
| `added` | `DateTimeField` | Set once, on creation | When the details were withheld | Not set by hand |
| `withheld_by` | `ForeignKey` to the user model | `None` | Who decided. Deleting that person leaves it empty. No reverse accessor | A person or `None` |

## Withholding

`Withholding(person)` is in `fairdm.contrib.contributors.services.withholding`. A refusal is a `WithholdingRefused`, an exception whose message is the sentence the person reads. `WITHHELD_NAME` is the translatable placeholder, "Name withheld".

| Method | Returns | What it does |
|---|---|---|
| `withhold(by)` | `WithheldProfile` | In one transaction, locks the person, copies the details into a `WithheldProfile`, deletes the person's `ContributorIdentifier` rows, clears the name, first and last names, other names, biography, links, image reference and synced registry data, and sets the name to `WITHHELD_NAME`. Raises `WithholdingRefused`, changing nothing, when the person can sign in (`Person.can_sign_in()`) or the name is already withheld |
| `restore()` | `Person` | Copies the details back, recreates the identifiers and deletes the `WithheldProfile`. Raises `WithholdingRefused`, changing nothing, when the name is not withheld or an identifier's value is now held by another profile |

The credits, the email, the account state and the affiliations are not touched, so the person stays credited on every record under the placeholder. The image file stays on disk and only the reference goes. Recreating an identifier on restore queues a sync, as any new identifier does.

A profile with its name withheld cannot be joined to an account with `join_profile` or merged with `merge_persons`, so its kept details are never deleted with the profile or copied into another person's other names. `find_duplicate_candidates` and `detect_duplicate_contributors` leave it out, because every withheld profile shares one name. See [Profile claiming](profile-claiming.md).

The ORCID and ROR sync task reads the contributor again under a row lock before it saves and returns `False` without saving when the identifier it fetched for no longer exists, so a sync that was already running cannot write a withheld name back.
