# What registering a type produces

Registering a sample or measurement type gives it a form, a table, a filter set, an API serializer and an admin class, and puts the type into the portal's listings, menu and API. You write a model and a short configuration, and the rest follows from them.

Everything a visitor or a researcher sees of a type comes from that registration: the page that edits a record, the table that lists records, the filters above it, the API endpoints, the administration pages and the type's place in the menu. A short [registration class](../../portal-developers/how-to/your-data-model/register-a-sample-or-measurement-type.md) names a model and the fields that matter, and [FairDM builds the parts from it](configuration-over-code.md) instead of asking you to write them. Knowing what is built, and from what, tells you what to expect from a new type and which part to replace when the result is not what you want.

## One configuration, five components

From a configuration the registry builds five components, each with the library that already does that job.

| Component | Built with | Used by |
|---|---|---|
| Form | Django forms and crispy-forms | The **Edit details** page of a record of the type |
| Table | django-tables2 | The type's listing |
| Filter set | django-filter | The type's listing and its API endpoints |
| Serializer | Django REST Framework | The type's API endpoints and the API documentation |
| Admin | Django's admin | The administration interface |

Each component is reached through an accessor such as `get_table_class()`, and the accessor builds or resolves the class again on every call. A portal that overrides one accessor therefore changes what the whole framework receives. Only the admin class is also built early, when the type is registered.

The columns of the type's import and export file come from the same configuration, as [a table schema](../reference/import-and-export/table-schema.md) worked out each time it is needed. The file starts with the identifiers and the name, then the type's own fields, then the status and location columns every record has.

## What each component chooses

Each generator looks at the types of the fields it is given and makes a choice for each one.

- **The form** gives a date field a date input, a date and time field a date and time input, and a `TextField` or a long `CharField` a text area. A relation to a project, a dataset, a sample or a measurement becomes a search box over the records the person may see.
- **The table** shows a column for each field and a link on the name. It leaves out text fields, `CharField`s longer than 200 characters and geometry fields, so one long value cannot push the other columns off the page. Every table also has a dataset icon and the **Latitude** and **Longitude** of the record's location.
- **The filter set** gives dates a range of two dates, numbers a range, fields with choices a choice list and text a case-insensitive match. A relation to a project, a dataset, a sample or a measurement becomes a search box over the records a visitor may see. The set also carries a search box over the type's name and identifiers and over any search paths the configuration lists.
- **The serializer** carries the fields every sample or measurement has, then the type's own fields, then the descriptions, dates, identifiers, keywords and contributors of the record. A relation to a record appears as a reference to it, and any other relation as its text.
- **The admin** extends the polymorphic child admin of its kind. The changelist shows up to five columns, and its search and its filters are built from the types of the fields. The add and change forms show the fields every record has, then every field the type adds.

The form and the filter set also carry [the framework's mixins](../../adr/0006-generated-components-carry-the-framework-mixins.md) for their kind of record, so a type that writes neither still gets the same widgets and dataset scoping as one that writes both.

## What the portal adds

Registration also changes the portal around the components. For each type the portal has:

- A listing page at `collections/samples/<model name>/` or `collections/measurements/<model name>/`, under the URL name `<model name>-list`, which [keeps listings apart from the pages of single records](../../adr/0017-listings-are-addressed-and-named-apart-from-records.md). The listing can also be downloaded as a file.
- An entry in the menu, named by the model's `verbose_name_plural`, under **Samples** or **Measurements**.
- A row of tabs above each listing, one for every registered type of the same kind, each with its count of published records. The tab of the type you are on is marked.
- A row in the list of types on the landing page that visitors see, with the type's description and the number of records that a visitor who is not signed in can see. The list shows the five types with the most records.
- API endpoints at `api/v1/samples/<plural name>/` or `api/v1/measurements/<plural name>/`, where the plural name is `verbose_name_plural` in lower case with hyphens. They appear in the API documentation with the description, authority, citation and keywords from the configuration's metadata.
- An administration page, and a place in the polymorphic list of all samples or all measurements.
- A page on each dataset for importing a file of the type, which only people allowed to import into the dataset can open.
- A line on the page of each dataset that holds records of the type, with the labels of the fields in the type's table list.

The page of each record is the same for every type, and [a type can have a template of its own](../../portal-developers/guides/sample-and-measurement-types.md#a-page-of-its-own).

Renaming `verbose_name_plural` changes the type's API address, and nothing redirects from the old one. Anyone who reads the old address breaks, so [changing a type's API address](../../portal-developers/how-to/forms-filters-and-the-api/change-a-types-api-address.md) is a decision to make on purpose.

## What a listing shows

A listing shows the records of its type that sit in published datasets and are not hidden by a private project. [It shows the same rows to every viewer](../../adr/0013-a-listing-shows-published-records-only-for-everyone.md), and signing in changes nothing. Publication is a flag on the dataset that an administrator sets in the administration interface. It is separate from the dataset's visibility, so a private dataset that is published contributes its records to the listings. Each row carries a dataset icon that links to the dataset unless the dataset is private, so the listing never links to a page that the reader could not open.

A portal that has registered a type and published no dataset has empty listings.

## What registration does not produce

- **A screen for creating a record.** The portal has no screen that creates one sample or measurement at a time. Records arrive through the administration interface, through the API or in [a file imported into a dataset](../reference/import-and-export/records-import.md).
- **A registrable base.** `Sample` and `Measurement` are never registered, only their types, because [the database stores each type in a table of its own](../../portal-developers/guides/sample-and-measurement-types.md#how-types-are-stored).

## Mistakes appear at start-up

The registry checks a configuration as it is built and refuses what could not work. It refuses a field name that does not exist, a component with both a field list and a class, a class on the wrong base, a model registered twice and a search path that a text match cannot read, among [other refused configurations](../reference/registering-types/model-configuration.md#refused-configurations). The refusal stops the portal when it starts, so a visitor does not find the mistake.
