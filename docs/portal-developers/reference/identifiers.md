# Identifiers

A project, dataset, sample or measurement carries identifiers such as a DOI. FairDM checks the form of a DOI and of an IGSN, and asks doi.org whether a well-formed one is known. The checks live in {py:mod}`fairdm.core.identifiers`.

`AbstractIdentifier.clean()` calls `normalise_identifier()` and then `validate_identifier()`, so `full_clean()`, a model form and the record's identifiers page all refuse a value in the wrong form. Code that stores an identifier without `full_clean()` calls them itself.

## The forms

| Type | Form | Example |
|---|---|---|
| DOI | `10.<registrant>/<suffix>`, the registrant four or more digits | `10.1000/xyz123` |
| IGSN | A DataCite DOI in that form, or a legacy handle `10273/<suffix>` | `10.60516/AU1101`, `10273/BGRB5054RX05201` |

Every other type accepts any value.

## Functions

Each function takes the address of the identifier's type and the value, and acts only on a DOI and an IGSN.

### {py:func}`~fairdm.core.identifiers.normalise_identifier`

- **Signature**: `normalise_identifier(type_id, value)`
- **What it does**: Removes the prefix a DOI or an IGSN is commonly pasted with: `https://doi.org/`, `http://doi.org/`, `https://dx.doi.org/`, `http://dx.doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:`.
- **Accepts**: The address of the identifier's type, and the value.
- **Returns**: The bare value for a DOI and an IGSN. Any other value as it was.

```{literalinclude} ../example/reference/identifiers.py
:language: python
:start-after: "# normalise_identifier"
:end-before: "# validate_identifier"
```

### {py:func}`~fairdm.core.identifiers.validate_identifier`

- **Signature**: `validate_identifier(type_id, value)`
- **What it does**: Refuses a value that does not have the form its type defines, as [the forms](#the-forms) list. Every other type accepts any value.
- **Accepts**: The same, with the value already normalised.
- **Returns**: Nothing.
- **Raises**: `ValidationError` with a message that names the form expected.

```{literalinclude} ../example/reference/identifiers.py
:language: python
:start-after: "# validate_identifier"
:end-before: "# resolver_link"
```

### {py:func}`~fairdm.core.identifiers.resolver_link`

- **Signature**: `resolver_link(type_id, value)`
- **What it does**: Gives the address a DOI, or an IGSN in its DOI form, resolves at.
- **Accepts**: The same.
- **Returns**: The address at `https://doi.org/` with the value encoded. `None` for any other type and for a legacy IGSN handle.

```{literalinclude} ../example/reference/identifiers.py
:language: python
:start-after: "# resolver_link"
:end-before: "# does_not_resolve"
```

### {py:func}`~fairdm.core.identifiers.does_not_resolve`

- **Signature**: `does_not_resolve(type_id, value)`
- **What it does**: Makes one `HEAD` request to `https://doi.org/` with a three-second timeout and does not follow a redirect. A network failure, a timeout and any answer other than "not found" return `False`: the lookup warns about a mistake and never reports that it could not check.
- **Accepts**: The same.
- **Returns**: `True` only when `https://doi.org/` answers that it has no such identifier.

```{literalinclude} ../example/reference/identifiers.py
:language: python
:start-after: "# does_not_resolve"
```

## Where each runs

- The identifiers page of a record (`EditIdentifiers`) calls `does_not_resolve()` after saving, for each row added or changed, and shows a warning message for each identifier that does not resolve. The identifier stays saved.
- The record page links each identifier with `resolver_link()` and its copy button copies that link, or the value where there is no link.

A test that saves an identifier through the identifiers page must not reach doi.org. Patch `requests.head`, as the FairDM test suite does.
