# Identifiers

The Identifiers screen records the identifiers that name a record outside the portal, such as a DOI.

Projects, datasets, samples and measurements all have it. The screen is the same on all four, and only the identifier types differ. The record's portal ID is made by the portal and is not a row here.

## Where to find it

Open the record's page and choose **Edit** beside **Identifiers** in the **Details** panel. The address is the record's own address followed by `identifiers/`, such as `/samples/<portal ID>/identifiers/`. The same pattern holds for `/projects/`, `/datasets/` and `/measurements/`.

The control appears when you may change the record.

## The table of identifiers

The screen is a table with one row for each identifier the record carries. Each row pairs a **Type** with an **Identifier**.

- The **Type** menu offers the identifier types of the record's kind.
- The **Identifier** is the value, such as `10.5555/example`.
- Each row has a **Remove** control, which marks the row for deletion.

A record can carry each type once. **Add row** adds an empty row, and it is switched off once every type has one. A value can name only one record in the whole portal, and one that another record already uses is refused with "The identifier" followed by the value and "is already in use."

| Record | Identifier types |
|---|---|
| Project | DOI, Grant Number, Proposal Identifier |
| Dataset | DOI |
| Sample | IGSN, DOI |
| Measurement | DOI |

### When there are no identifiers

The table has no rows and shows only **Add row**.

## What the portal checks

A **DOI** must have the form `10.<registrant>/<suffix>`. An **IGSN** must be a DataCite DOI in that form, or a legacy handle in the form `10273/<suffix>`. A prefix such as `https://doi.org/`, `https://igsn.org/`, `doi:` or `igsn:` is removed. A value in any other form is refused with a message that gives the form expected.

After you save a DOI, or an IGSN in its DOI form, that you added or changed, the portal asks doi.org whether it knows it. When doi.org says it does not, the page you arrive on shows a warning and the identifier is saved anyway. No other identifier type is checked for its form.

## Where they appear

The record's page lists every identifier in its **Identifiers** card. A DOI, or an IGSN in DOI form, links to doi.org, and a legacy IGSN handle is shown without a link. A button beside each copies its link, or its value when it has no link. The card also shows the **Local ID** when the record has one, the **Portal ID** and the **Permalink**, which is the portal's address followed by the portal ID. A sample's citation uses its IGSN and a measurement's uses its DOI.

## The buttons

The screen ends with **Save & continue** and **Save & continue editing**. Both save and open the record's page, which shows "Saved" followed by the record's name.

## What you can do here

- [Add an identifier](editing-a-record.md#identifiers), change one or its type, or remove one.
- Leave without saving by going back to the record's page.
- Change the record's other details, starting from [Editing a record](editing-a-record.md).
