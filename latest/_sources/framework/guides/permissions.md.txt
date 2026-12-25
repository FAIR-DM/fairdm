# Permissions

What a person may do with a project, dataset, sample or measurement is decided by one number stored on their credit for it, and by the portal role they hold. Every page, list and template asks the same question of the same code, so the answers cannot disagree.

This guide builds on [Plugins](plugins.md) and keeps to the loans addon, where the sample's team sees the loans and the people who may edit the sample decide them. It explains how a level becomes a permission, what a portal role adds, how a page asks and which records a person may see at all. [Record access](../../users/explanation/record-access.md) gives the same rules to the people who use a portal.

## A level on a credit

A person is credited on a record at a level: `VIEW`, `EDIT` or `MANAGE`. Each includes the ones before it, and the numbers let "at least this level" be a comparison:

```pycon
>>> from fairdm.contrib.contributors.choices import ContributionLevel
>>> [(level.name, level.value, level.label) for level in ContributionLevel]
[('VIEW', 1, 'Can view'), ('EDIT', 2, 'Can edit'), ('MANAGE', 3, 'Can manage')]
```

The level is the only thing stored. [`Crediting`](contributors-and-credit.md) is the one place that changes it. Everything else is derived by `RecordLevelBackend`, the backend that answers every `has_perm(perm, record)` question about a core record of any registered type. It looks up the level the permission needs in `REQUIRED_LEVEL` and compares:

```pycon
>>> from fairdm.contrib.contributors.access import REQUIRED_LEVEL
>>> REQUIRED_LEVEL["view_sample"], REQUIRED_LEVEL["change_sample"], REQUIRED_LEVEL["delete_sample"]
(<ContributionLevel.VIEW: 1>, <ContributionLevel.EDIT: 2>, <ContributionLevel.MANAGE: 3>)
```

So someone credited on a sample at the edit level may change it and may not delete it:

```pycon
>>> person.has_perm("sample.change_sample", sample)
True
>>> person.has_perm("sample.delete_sample", sample)
False
```

A registered type asks the same question under its own name, so `sediments.change_sedimentsample` is answered from the level that `change_sample` needs. A permission that isn't in `REQUIRED_LEVEL` is refused, whoever asks. A permission your own record type adds in `Meta.permissions` has to be added to the mapping with the level that carries it, or nobody holds it.

:::{admonition} A stored permission grants nothing here
:class: warning

A permission stored with django-guardian for a project, dataset, sample or measurement is never read. `assign_perm("change_sample", person, sample)` stores a row, and `person.has_perm("sample.change_sample", sample)` is still `False`. Credit the person at a level instead. [ADR 0025](../../adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md) records why one level replaced a set of rows.
:::

## Levels reach downward

A level on a record applies to the records below it. A level on a project applies to its datasets, and a level on a dataset applies to its samples and measurements. `RecordAccess` lists the records a record takes its levels from, nearest first, and reads the highest level the person holds on any of them:

```pycon
>>> from fairdm.contrib.contributors.access import RecordAccess
>>> RecordAccess(sample).above == [sample.dataset, sample.dataset.project]
True
>>> RecordAccess(sample).level_of(person)
<ContributionLevel.EDIT: 2>
```

A measurement follows its own dataset and not its sample's. A measurement made on a sample of another dataset belongs to whoever is on the dataset that holds the measurement, which is how provenance can cross datasets without handing over the other dataset's rights ([ADR 0015](../../adr/0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md)).

A record always keeps someone who can sign in and manage it. `RecordAccess.refuse_move_without_manager` is called from each record's `clean`, so a change of dataset that would leave a record with nobody to manage it is refused with the code `no_manager`. The members of `RecordAccess` are in the [reference](../reference/contribution-levels-and-record-access.md#recordaccess).

## Portal roles

A level reaches one record's team. A portal role reaches every record, and FairDM ships four of them: Portal Administrator, Data Curator, Community Manager and Developer. They are declared in `fairdm/portal_roles.py` as a name and an explicit list of permissions, and installed when the portal migrates:

```pycon
>>> from fairdm.portal_roles import PortalRoles
>>> PortalRoles.shipped_names()
['Portal Administrator', 'Data Curator', 'Community Manager', 'Developer']
>>> PortalRoles.rights_carrying()
['Portal Administrator', 'Data Curator', 'Community Manager']
```

Django answers `False` to every object-level question about a permission granted model-wide, so a curator holding `change_sample` could not change any sample. `PortalRolePermissionBackend` derives the object-level answer from membership of a shipped role. Only that route counts. A permission granted straight to a person, or through a group the portal made up, gives a right on no individual record:

```pycon
>>> PortalRoles.reaches_every_record(curator, "sample.change_sample")
True
>>> PortalRoles.reaches_every_record(store_staff, "sample.change_sample")
False
```

The result reaches the loans addon without it knowing. A Data Curator who is credited on nothing passes `can_edit`, so the decision page opens for them, and `RecordAccess(sample).level_of(curator)` is `None` all the same. Ask what a person may do with `has_perm`, never with a role name. [ADR 0019](../../adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md) records why the role is the unit, and [Define a portal role of your own](../how-to/define-a-portal-role-of-your-own.md) shows how a portal adds one.

## Asking in a page

A plugin asks through `can_open`, which refuses a record its reader may not see before it reads the plugin's own `check` and `permission`, as [Plugins](plugins.md#who-may-open-it) explains. The addon's `check` functions are one line each, and all three ask `holds_level`:

```{literalinclude} ../example/loans/access.py
:language: python
:caption: loans/access.py
```

`holds_level(request, "edit", sample)` asks the permission the record's own pages are opened with: `view_<model>` for `"view"`, `change_<model>` for `"edit"` and `delete_<model>` for `"manage"`. A level held on a record above counts, and so does a portal role. It answers `False` for a visitor, on a public record as on a private one, and for anything that isn't a project, dataset, sample or measurement. A level that doesn't exist raises `ValueError`:

```text
ValueError: 'write' is not a level; use one of view, edit, manage
```

The answer is remembered for the rest of the request, so asking again about the same record costs nothing.

## Part of a page

A template asks the same question with the `holds_level` tag, so a view needs no code to work out the answer. The loans tab can offer the team a link to its requests:

```{literalinclude} ../example/loans/templates/loans/review_link.html
:language: django
:caption: loans/templates/loans/review_link.html
```

On a plugin page `object` is the record. The link is `c-button`, FairDM's own component, and `{% plugin_url 'loans' %}` builds the address from the record the page belongs to. The tag decides what a page shows and never who may open another page. A link it hides still leads somewhere, and the page behind it applies its own `check`, as the decision page does.

## Records people may see

Opening a record and seeing it are separate questions. A sample or measurement is released when its own dataset is public and published and no private project holds that dataset. A level on the record, or on its dataset or project, shows it as well. `visible_to` puts both rules in one queryset:

```pycon
>>> from fairdm.core.sample.models import Sample
>>> set(Sample.objects.visible_to(None)) == {released}
True
>>> set(Sample.objects.visible_to(team)) == {released, hidden}
True
```

A visitor and a stranger get the released samples only. Someone credited on one sample sees that sample and not its siblings. A user whom a portal role reaches on every dataset sees everything. The dataset queryset has the same method, called on `Dataset.all_objects`, because `Dataset.objects` leaves out private datasets. [Records](records.md#managers-and-visibility) gives the managers in full.

Two more queryset methods read levels. `with_level(user, level)` returns the records on which a user holds at least that level. `accessible_to(user, level)` adds every record when a shipped role's right reaches them all, and is what choice lists and filters offer. Use them in place of django-guardian's `get_objects_for_user`, which finds nothing for the four core models.

A listing is one answer for everyone ([ADR 0013](../../adr/0013-a-listing-shows-published-records-only-for-everyone.md)), so a viewer's level never changes what a portal-wide list shows. A page scoped to a dataset or a record answers its own question.

## Models of your own

django-guardian is still in use for the models the levels don't cover, an organization or a polymorphic model of your own. A permission declared on a polymorphic base is stored under the base's content type, so guardian's functions miss it when you give them a subclass. FairDM's helpers retarget the record to its base when the base declares the permission:

```python
from fairdm.contrib.contributors.models import Organization
from fairdm.core.utils import (
    assign_perm,
    get_objects_for_user,
    get_perms,
    remove_perm,
)

assign_perm("change_contributor", archivist, repository)
archivist.has_perm("contributors.change_contributor", repository)  # True
get_perms(archivist, repository)  # ["change_contributor"]
get_objects_for_user(archivist, "contributors.change_organization", Organization)
remove_perm("change_contributor", archivist, repository)
```

The helpers cover a model that names its base with `type_of`. `Contributor` does, and so does a model of your own that declares it. `get_perms` merges the rows stored against the subclass and against its base. `get_objects_for_user` works out the base permission from the subclass name and narrows your queryset by it.

## Decisions behind it

Three records explain the rules that might otherwise look arbitrary. [ADR 0012](../../adr/0012-every-page-states-its-own-access-rules.md) makes each page state its own rule, so what guards a page can be read from the page. [ADR 0055](../../adr/0055-no-page-opens-a-record-its-reader-may-not-see.md) makes the record's visibility apply before any page's rule, so a page that states nothing fails closed. [ADR 0025](../../adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md) makes one level the whole story of a team's rights.
