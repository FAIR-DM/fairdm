# Identifiers

A project, dataset, sample or measurement carries identifiers such as a DOI. FairDM checks the form of a DOI and of an IGSN, and asks doi.org whether a well-formed one is known. The checks live in {py:mod}`fairdm.core.identifiers`.

`AbstractIdentifier.clean()` calls `normalise_identifier()` and then `validate_identifier()`, so `full_clean()`, a model form and the record's identifiers page all refuse a value in the wrong form. Code that stores an identifier without `full_clean()` calls `validate_identifier()` itself. Every save of a project's, dataset's, sample's or measurement's identifier normalises the value and refuses one that any of them already holds, through `CheckedIdentifierSave` in `fairdm.core.abstract`, so an import, the API and a script are held to the same uniqueness as a form.

## The forms

| Type | Form | Example |
|---|---|---|
| DOI | `10.<registrant>/<suffix>`, the registrant four or more digits | `10.1000/xyz123` |
| IGSN | A DataCite DOI in that form, or a legacy handle `10273/<suffix>` | `10.60516/AU1101`, `10273/BGRB5054RX05201` |
| ORCID iD | Four groups of four digits joined by hyphens, the last character a digit or `X`, with a correct check digit | `0000-0002-1825-0097` |
| ISNI | Sixteen digits or `X`, in groups of four, with a correct check digit | `0000 0001 2281 955X` |
| ROR ID | The bare ID, stored without `https://ror.org/` | `02nr0ka47` |

Every other type accepts any value.

## Functions

Each function takes the address of the identifier's type and the value, and acts only on the types the forms table lists.

### {py:func}`~fairdm.core.identifiers.normalise_identifier`

- **Signature**: `normalise_identifier(type_id, value)`
- **What it does**: Removes the prefix a DOI or an IGSN is commonly pasted with: `https://doi.org/`, `http://doi.org/`, `https://dx.doi.org/`, `http://dx.doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:`.
- **ROR IDs**: Removes the address `https://ror.org/`, with or without `www.` and with `http` or `https`, so a ROR ID is stored as the bare ID.
- **Accepts**: The address of the identifier's type, and the value.
- **Returns**: The bare value for a DOI, an IGSN and a ROR ID. Any other value as it was.

```{literalinclude} ../example/reference/identifiers.py
:language: python
:start-after: "# normalise_identifier"
:end-before: "# validate_identifier"
```

### {py:func}`~fairdm.core.identifiers.has_valid_check_digit`

- **Signature**: `has_valid_check_digit(value)`
- **What it does**: Checks the last character of an ORCID iD or an ISNI against the fifteen before it, worked out with ISO 7064 MOD 11-2, `X` standing for 10. Hyphens and spaces between the groups are ignored.
- **Accepts**: The identifier, already known to be in its form.
- **Returns**: `True` when the check digit is correct.

### {py:func}`~fairdm.core.identifiers.validate_person_identifier`

- **Signature**: `validate_person_identifier(type_id, value)`
- **What it does**: Refuses an ORCID iD or an ISNI in the wrong form or with a wrong check digit. `validate_identifier` calls it for those two types.
- **Accepts**: `ORCID` or `ISNI`, and the value.
- **Returns**: Nothing.
- **Raises**: `ValidationError` with the code `invalid_orcid` or `invalid_isni`, and a message naming the form expected or the wrong check digit.

### {py:func}`~fairdm.core.identifiers.validate_identifier`

- **Signature**: `validate_identifier(type_id, value)`
- **What it does**: Refuses a value that does not have the form its type defines, as [the forms](#the-forms) list. A ROR ID has no form checked here. Every other type accepts any value.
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
