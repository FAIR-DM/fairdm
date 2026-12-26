# Identifiers

A project, dataset, sample or measurement carries identifiers such as a DOI. FairDM checks the form of a DOI and of an IGSN, and asks doi.org whether a well-formed one is known. The checks live in `fairdm.core.identifiers`.

```python
from fairdm.core.identifiers import (
    does_not_resolve,
    normalise_identifier,
    resolver_link,
    validate_identifier,
)
```

`AbstractIdentifier.clean()` calls `normalise_identifier()` and then `validate_identifier()`, so `full_clean()`, a model form and the record's identifiers page all refuse a value in the wrong form. Code that stores an identifier without `full_clean()` calls them itself.

## The forms

| Type | Form | Example |
|---|---|---|
| DOI | `10.<registrant>/<suffix>`, the registrant four or more digits | `10.1000/xyz123` |
| IGSN | A DataCite DOI in that form, or a legacy handle `10273/<suffix>` | `10.60516/AU1101`, `10273/BGRB5054RX05201` |

Every other type accepts any value.

## Functions

| Function | Arguments | Returns |
|---|---|---|
| `normalise_identifier(type_id, value)` | The address of the identifier's type, and the value | The value without `https://doi.org/`, `http://doi.org/`, `https://dx.doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:`, for a DOI and an IGSN. Any other value as it was. |
| `validate_identifier(type_id, value)` | The same | Nothing. Raises `ValidationError` with a message that names the form expected. |
| `resolver_link(type_id, value)` | The same | The address at `https://doi.org/` with the value encoded, for a DOI and an IGSN in its DOI form. `None` for any other. |
| `does_not_resolve(type_id, value)` | The same | `True` only when `https://doi.org/` answers that it has no such identifier. |

`does_not_resolve()` makes one `HEAD` request to `https://doi.org/` with a three-second timeout and does not follow a redirect. A network failure, a timeout and any answer other than "not found" return `False`: the lookup warns about a mistake and never reports that it could not check.

## Where each runs

- The identifiers page of a record (`EditIdentifiers`) calls `does_not_resolve()` after saving, for each row added or changed, and shows a warning message for each identifier that does not resolve. The identifier stays saved.
- The record page links each identifier with `resolver_link()` and its copy button copies that link, or the value where there is no link.

A test that saves an identifier through the identifiers page must not reach doi.org. Patch `requests.head`, as the FairDM test suite does.
