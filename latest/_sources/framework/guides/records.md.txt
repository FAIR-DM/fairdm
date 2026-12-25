# Records

Every record in a portal is a project, a dataset, a sample or a measurement. They share their fields and methods, they own one another in a fixed order, and the sample and measurement bases are polymorphic so that each portal can add types of its own.

This guide builds on [Plugins](plugins.md) and uses the sediment cores portal and the loans addon that the framework guides share. It describes the models and their managers, the sample relationships, the permanent links and the activity that FairDM records. How a person's access to a record is decided is in [Permissions](permissions.md), and how a portal adds a type is in [Registering a type](../../portal-developers/guides/registering-a-type.md).

## How records relate

A project groups datasets, a dataset holds samples and measurements, and a measurement is made on a sample:

```{mermaid}
erDiagram
    Organization |o--o{ Project : owns
    Project |o--o{ Dataset : holds
    Dataset ||--o{ Sample : holds
    Dataset ||--o{ Measurement : holds
    Sample ||--o{ Measurement : "is measured by"
    Sample }o--o{ Sample : "SampleRelation"
```

A project is optional for a dataset, and a dataset is not optional for a sample or a measurement. Each reaches its children through a related name, whatever the child's type:

```pycon
>>> dataset.project.datasets.all()
<QuerySet [<Dataset: Lake Constance cores>]>
>>> dataset.samples.all()
<PolymorphicQuerySet [<SedimentSample: C-14>]>
>>> dataset.measurements.all(), sample.measurements.all()
```

Deleting a project deletes its datasets, and deleting a dataset deletes its samples and measurements. A sample that still has measurements can't be deleted by itself, because `Measurement.sample` restricts it and Django raises `RestrictedError`. The restriction doesn't stand in the way of deleting the dataset that holds both.

## What every record has

The four models inherit one set of fields from `BaseModel` and `fairdm.db.models.Model`:

| Field | What it holds |
|---|---|
| `uuid` | The portal ID. A letter naming the kind (`p`, `d`, `s` or `m`) followed by 22 characters, generated on save and never edited. It is what addresses and the API use |
| `name` | The title, up to 300 characters |
| `image` | A picture, kept within 2400 by 1600 pixels |
| `keywords` | Controlled keywords from any loaded vocabulary |
| `tags` | Free words |
| `options` | A JSON value for settings of your own |
| `added`, `modified` | When the record was created and last saved. Neither is editable |

A record also answers `get_absolute_url()`, `get_api_url()` (`None` when its class has no API route), `get_abstract()` and the credit methods `add_contributor()`, `is_contributor()` and `get_direct_contributors()`. `add_contributor()` credits through [`Crediting`](contributors-and-credit.md), the one place a record's credit changes. The full signatures are in the [Python API](../reference/python-api.md), and the fields of [`Project`](../reference/project.md) and [`Dataset`](../reference/dataset.md) are on their pages.

## Samples and measurements

`Sample` and `Measurement` are polymorphic bases. A portal's own type extends one, and a query on the base returns each row as its own type. In the sediment cores portal a sample comes back as a `SedimentSample` with its `core_number` and `depth`:

```pycon
>>> from fairdm.core.sample.models import Sample
>>> type(Sample.objects.get(pk=sample.pk))
<class 'sediments.models.SedimentSample'>
>>> type(sample.get_non_polymorphic_instance())
<class 'fairdm.core.sample.models.Sample'>
```

`get_non_polymorphic_instance()` fetches the record again as the base, which is what a lookup keyed on the base needs. Both bases declare `type_of`, the base class a subclass belongs to. The permission helpers and the access checks read it to treat a `SedimentSample` as a `Sample`.

The base itself can't be saved. A `Sample` created directly is refused, and `clean()` refuses it as well so a form or the admin shows an error rather than a server error:

```text
Cannot create base Sample instances directly. Please use a specific sample type subclass.
```

A measurement's `value` and `uncertainty`, and how `get_value()` presents them, belong to the type. The [measurement types guide](../../portal-developers/guides/measurement-types.md) covers them.

## Managers and visibility

A record's manager decides which rows a bare query reaches. `Sample.objects` and `Measurement.objects` return every row. `Project.objects` does too. `Dataset.objects` is different. It leaves out private datasets, and `Dataset.all_objects` is the manager that reaches all of them:

```python
from fairdm.core.dataset.models import Dataset

Dataset.objects.all()  # public datasets only
Dataset.all_objects.all()  # every dataset
```

The narrowing is on the default manager because most reads of a dataset are public ones. Code that has to reach a private dataset, to check what a person holds on it, names `all_objects`. Following a foreign key to a private dataset and cascading a deletion to one both use Django's base manager, so neither is affected.

The rest of what a queryset does for visibility is a method you choose, not a default. [ADR 0018](../../adr/0018-publication-is-a-queryset-method-not-a-default-manager.md) records why. Narrowing a default would have silently changed every place that already reads the manager.

| Method | On | Returns |
|---|---|---|
| `published()` | datasets, samples, measurements | Records whose own dataset is published |
| `outside_private_projects()` | datasets, samples, measurements | Records with no project, or a public one |
| `get_visible()` | projects, datasets | Public records, and for datasets those outside a private project |
| `visible_to(user)` | samples, measurements, datasets | Records the user may see |
| `with_level(user, level)`, `accessible_to(user, level)` | all four | Records on which the user holds a level |
| `with_related()`, `with_metadata()` | samples, measurements, datasets | The same rows with related rows loaded |

`published()` and `visible_to()` answer different questions. Publication is a flag on the dataset and is independent of its visibility, so a dataset can be published and private ([ADR 0014](../../adr/0014-publication-is-a-separate-flag-from-visibility.md)). A sample is listed when its own dataset is published, and never because of a record it points at ([ADR 0015](../../adr/0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md)). `visible_to` is about a person, and [Permissions](permissions.md#records-people-may-see) gives its rules.

Every method returns a queryset, so they chain with each other and with your own. The addon uses `visible_to` to list a borrower's requests for the samples a viewer may see, so a request never names a sample the viewer couldn't open:

```{literalinclude} ../example/loans/queries.py
:language: python
:caption: loans/queries.py
```

A private project hides what is public beneath it. A public, published dataset inside a private project is left out of `get_visible()`, `outside_private_projects()` and every sample's `visible_to(None)`.

## Sample relationships

A sample can come from another, such as a section cut from a core. `SampleRelation` records it with the child as `source` and the parent as `target`. `child_of` is its only type:

```python
from fairdm.core.sample.models import SampleRelation

SampleRelation.objects.create(source=section, target=core, type="child_of")
```

Both samples have to be saved first, and each can be of any registered type. Either sample reads the relationship, and each method returns samples of their own types:

```pycon
>>> core.get_children(), section.get_parents()
>>> core.get_descendants(depth=1)  # direct children only
>>> piece.get_ancestors(depth=2)  # parents and grandparents
>>> from fairdm.core.sample.models import Sample
>>> Sample.objects.by_relationship(related_to=core)  # the children of core
```

`get_descendants()` and `get_ancestors()` walk the whole chain unless `depth` stops them. `by_relationship()` looks across the table, and with no `related_to` it returns every sample in a matching relation.

A relationship is refused on `save()`, in a form and in the admin, in three cases. A sample can't relate to itself, and the message is `Sample cannot relate to itself`. A relationship whose reverse already exists with the same type is a `ValidationError`, so `core` can't be a child of `section` when `section` is a child of `core`. The same source, target and type saved twice breaks a unique constraint and raises `IntegrityError`. The relation has no field for a reason, so put the reason in a description of the child.

## Permanent links

A record's permalink is its portal ID at the root of the portal: `/` and then the `uuid`. It keeps opening the record when the addresses of its pages change ([ADR 0042](../../adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md)).

```pycon
>>> from fairdm.views.permalink import get_permalink
>>> get_permalink(dataset)
'/dxK…Wq/'
>>> get_permalink(dataset, request)
'https://portal.example.org/dxK…Wq/'
```

With a request the link is absolute for its host. The route is named `permalink` and takes the portal ID, whose first letter says which overview to open (`project:overview`, `dataset:overview`, `sample:overview`, `measurement:overview` or `contributor:overview`). `PermalinkView` answers 302 and carries the query string. It looks nothing up, so a link to a record the visitor may not open leads to the overview's own 404, which is the answer for a record that doesn't exist.

The route is last in the URL configuration, so a page that a portal or an addon declares at the root always wins. A root page whose path has the shape of a portal ID, a letter and 22 characters, would hide that record's link. In a template, `{% permalink record as link %}` from the `fairdm` library returns the absolute link for the page's request.

## Recent activity

The project and dataset pages show a Recent activity panel and a full list. `fairdm.contrib.activity` records three events as django-activity-stream actions, each with `public=False`:

| Verb | Recorded when |
|---|---|
| `edited` | A project or dataset is saved with a field changed other than `modified`, `visibility` and `published`, or one of its descriptions, dates or identifiers is saved or deleted |
| `published` | A dataset is created published, or its `published` flag is set |
| `joined` | A contributor is credited on a project or dataset |

Nothing else is recorded. A project or dataset being created, and samples and measurements being added, are worked out from each record's own `added` time when the page is drawn. The actions are never public, so the panel reads them back through the record's own rules: `ActivityLines(record, user)` returns the lines for one viewer, newest first, and counts a sample or measurement only when the viewer may see it ([ADR 0045](../../adr/0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md)).

The full list is the `activity/` page of a project or dataset, a plugin registered with `menu=False` that applies the record page's own check. The panel shows the newest eight lines. A failure to record an action is logged and never reaches the save that caused it.

:::{admonition} Keep actstream's own pages out
:class: warning

Don't include `actstream.urls` in a portal's URLs. Some of django-activity-stream's views show actions that aren't public, to anyone who asks.
:::
