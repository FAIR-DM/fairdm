# Contribution levels and record access

A contribution carries one of three levels, and the level a person holds on a project, dataset, sample or measurement, or on a record above it, decides what they may do with the record. Every check in FairDM reads it through the pieces below: `ContributionLevel`, `REQUIRED_LEVEL`, `RecordAccess`, `RecordLevelBackend`, the queryset methods `with_level`, `accessible_to` and `visible_to`, and `ManagerOnlyFieldsMixin`.

A level follows [a rule recorded as a design decision](../../adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md), which readers meet as [who may open or change a record](../../users/explanation/record-access.md) and which the [permissions guide](../guides/permissions.md) shows how to apply. The methods of [`Crediting`](crediting.md) change a level.

## `ContributionLevel`

{py:class}`~fairdm.contrib.contributors.choices.ContributionLevel` is an `IntegerChoices`. Each level includes the ones before it and the values are integers, so "at least this level" is a comparison. A level is stored in `Contribution.level`.

| Name | Value | Label | Lets its holder |
|---|---|---|---|
| `VIEW` | 1 | Can view | Open the record. |
| `EDIT` | 2 | Can edit | Also change the record and the data in it. |
| `MANAGE` | 3 | Can manage | Also change its contributors and their levels, change its visibility and delete it. |

`Contribution.level` is empty for an organization, which holds no level, and may be empty for a person credited without one. A level on a project applies to its datasets, and a level on a dataset applies to its samples and measurements. A measurement follows its own dataset, not its sample's.

```pycon
>>> from fairdm.contrib.contributors.choices import ContributionLevel
>>> ContributionLevel.EDIT >= ContributionLevel.VIEW
True
>>> ContributionLevel.MANAGE.label
'Can manage'
```

## `REQUIRED_LEVEL`

{py:data}`~fairdm.contrib.contributors.access.REQUIRED_LEVEL` maps each permission codename a core record type declares to the level that carries it. A codename not in the mapping is refused.

| Level | Codenames |
|---|---|
| `VIEW` | `view_project`, `view_dataset`, `view_sample`, `view_measurement` |
| `EDIT` | `add_` and `change_` for each of `project`, `dataset`, `sample` and `measurement`, and `import_data`, `modify_metadata`, `change_project_metadata`, `change_dataset_metadata` |
| `MANAGE` | `delete_` for each of the four models, and `add_contributor`, `modify_contributor`, `change_project_settings`, `change_dataset_settings`, `can_publish` |

A registered type's own default permissions, such as `view_sedimentsample` of the `sediments` app, are read as the core model's. `FairDMObjectPermissions` asks for the concrete model's permission when an API viewset serves a proxy of a record type, so a proxy's reader is answered by the same levels. A permission that a record type adds in `Meta.permissions` must be added to `REQUIRED_LEVEL` with the level that carries it, or it is refused.

```pycon
>>> from fairdm.contrib.contributors.access import REQUIRED_LEVEL
>>> REQUIRED_LEVEL["change_dataset"].name
'EDIT'
```

## `RecordAccess`

{py:class}`~fairdm.contrib.contributors.access.RecordAccess` `(record)` answers what people may do on one record from the levels on its contributions. `record` is a project, dataset, sample or measurement of any registered type.

| Member | Returns | What it does |
|---|---|---|
| `RecordAccess.is_core_model(model)` | boolean | Whether `model` is one of the four core models. A registered subtype is not. |
| `RecordAccess.is_core_record(obj)` | boolean | Whether `obj` is an instance of one of the four core models or a registered subtype. `None` gives `False`. |
| `RecordAccess.key(record)` | `(content_type_id, object_id)` | The pair that names a record on a contribution. A polymorphic record is resolved to its real type first. |
| `model` | property, model class | The core model the record belongs to, whatever its registered type. |
| `kind` | property, string | The verbose name of that model: `project`, `dataset`, `sample` or `measurement`. |
| `above` | cached property, list | The records this one takes levels from, nearest first. A sample's list is its dataset and that dataset's project. |
| `required_level(perm)` | `ContributionLevel` or `None` | The level `perm` needs on the record. `perm` may carry its app label or not. `None` for a permission the mapping does not know. |
| `level_of(user)` | `ContributionLevel` or `None` | The highest level the user holds on the record or any record above it. `None` for a visitor, an inactive user and anyone who holds no level. It reads the record and the records above it in one query. |
| `levels_held(person_id)` | list of `(record, level)` | Every level the person holds on the record or above it. |
| `levels_for(person_ids)` | dictionary | The `levels_held` result for each of several people, in one query. |
| `own_level(person, held=None)` | `ContributionLevel` or `None` | The level the person holds from being listed on this record. Pass the `levels_for` result as `held` to skip a query. |
| `level_from_above(person, held=None)` | `(level, record)` | The highest level the person holds from a record above, and that record. `(None, None)` when there is none. |
| `people_above()` | list of `(person, level, source)` | Everyone who holds a level from a record above, at the highest they hold, ordered by name. |
| `managers()` | set of person ids | The people who can sign in and hold the manage level on the record or above it. A holder of a portal role does not count. |
| `can_manage(user)` | boolean | Whether the user may have `delete_<model>` on the record: the manage level on the record or above it, a Data Curator or a superuser. A model-wide permission held any other way gives `False`, as do a visitor and an inactive user. |
| `refuse_move_without_manager(parent_field)` | `None` | Raises `ValidationError` with the code `no_manager`, attached to `parent_field`, when a change of parent would leave a record that had someone who can manage it with nobody. `parent_field` is `"project"` for a dataset and `"dataset"` for a sample or measurement. A new record, a record whose parent did not change and a record that had no manager are never refused. |
| `on_chain(include_record=...)` | `(queryset, keys)` | The contributions with a level on the record and the records above it, or on the records above alone. The methods above use it. |

`Dataset.clean`, `Sample.clean` and `Measurement.clean` call `refuse_move_without_manager`.

```python
from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.contributors.choices import ContributionLevel

access = RecordAccess(sample)
access.above                                   # [dataset, project]
access.level_of(request.user)                  # ContributionLevel.EDIT, or None
access.required_level("sample.change_sample")  # ContributionLevel.EDIT
access.can_manage(request.user)
```

## Permission backends

`fairdm.setup()` provides these `AUTHENTICATION_BACKENDS`, in order.

| Backend | Answers |
|---|---|
| `django.contrib.auth.backends.ModelBackend` | Model-level permissions granted to the user or their groups. |
| `allauth.account.auth_backends.AuthenticationBackend` | Sign-in by email address. |
| {py:class}`~fairdm.core.permissions.PolymorphicObjectPermissionBackend` | Stored django-guardian rows for models other than the four core ones. It normalises a polymorphic instance to its base before the check. For a core record it answers `False`, so a stored row grants nothing there. |
| {py:class}`~fairdm.contrib.contributors.permissions.OrganizationPermissionBackend` | `manage_organization` on an organization, as [Organization](organization.md#management-of-an-organization) lists. |
| {py:class}`~fairdm.contrib.contributors.permissions.RecordLevelBackend` | Every `has_perm(perm, record)` question about a core record of any registered type. |
| {py:class}`~fairdm.permissions.PortalRolePermissionBackend` | Object-level questions for a permission held through a shipped portal role, as [Portal roles in code](portal-roles.md) lists. |

`RecordLevelBackend` grants a permission when the user's level on the record, or on a record above it, is at least the level `REQUIRED_LEVEL` gives the permission. It refuses an inactive user and a visitor. For an object that is not a core record, or a question with no object, it returns `False` and the other backends answer. A permission stored with django-guardian for a project, dataset, sample or measurement grants nothing, and for other models stored rows work as usual.

```python
user.has_perm("dataset.change_dataset", dataset)          # edit level or above
user.has_perm("sediments.delete_sedimentsample", sample)  # manage level or above
```

## Queryset methods

`ProjectQuerySet`, `DatasetQuerySet`, `SampleQuerySet` and `MeasurementQuerySet` take their level methods from {py:class}`~fairdm.core.managers.RecordLevelMixin`. The sample and measurement querysets add {py:class}`~fairdm.core.managers.RecordVisibilityMixin`.

| Method | On | Returns |
|---|---|---|
| `with_level(user, level)` | All four | The records on which the user holds at least `level`, on the record itself or from a record above, in one query. An empty queryset for `None`, a visitor and an inactive user. |
| `accessible_to(user, level)` | All four | `with_level(user, level)`, plus every record when the portal-wide right for the model reaches every record for the user, as `PortalRoles.reaches_every_record()` decides. That right is `view_<model>` for `VIEW` and `change_<model>` for `EDIT` and `MANAGE`. A superuser and a Data Curator hold it, and a model-wide permission held any other way does not count. Choice lists and filters offer what this returns. |
| `visible_to(user)` | Samples, measurements | The records of released datasets, which are public, published and not in a private project, and the records the user holds `VIEW` on. A superuser or a Data Curator sees every record, and a visitor sees released records only. |
| `visible_to(user)` | Datasets | `get_visible()` together with `accessible_to(user, VIEW)`, so a private project hides its datasets from anyone without a level. Call it on `Dataset.all_objects`. |
| `get_visible()` | Projects | Projects whose visibility is public. |
| `get_visible()` | Datasets | Public datasets that are not inside a private project. |
| `outside_private_projects()` | Datasets, samples, measurements | The records whose dataset has no project or a public one. |
| `published()` | Datasets, samples, measurements | The records whose own dataset is published. |

`Dataset.objects` leaves out private datasets. Use `Dataset.all_objects` when a query must reach them. {py:func}`~fairdm.core.managers.released_to_everyone` and {py:func}`~fairdm.core.managers.no_private_project` build the conditions `visible_to` and `outside_private_projects` use, as `Q` objects, with a prefix for the path to the dataset.

```python
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.core.dataset.models import Dataset
from sediments.models import SedimentSample

Dataset.all_objects.with_level(request.user, ContributionLevel.EDIT)
Dataset.all_objects.accessible_to(request.user, ContributionLevel.EDIT)
SedimentSample.objects.visible_to(request.user)
```

django-guardian's `get_objects_for_user` finds nothing for the four core models, so these querysets stand in for it.

## `ManagerOnlyFieldsMixin`

{py:class}`~fairdm.core.forms.ManagerOnlyFieldsMixin` leaves the fields that decide who gets into a record out of a form for anyone who cannot manage the record. A form for a record that does not exist yet leaves nothing out.

| Member | Type | What it does |
|---|---|---|
| `manager_only_fields` | tuple of field names, default `()` | The fields to leave out. |
| `withhold_manager_only_fields(request)` | method | Removes those fields from `self.fields` unless `RecordAccess(self.instance).can_manage(request.user)` is true. A `request` of `None` counts as someone who cannot manage. |

Call `withhold_manager_only_fields` once the form's fields exist. The shipped forms set these.

| Form | `manager_only_fields` |
|---|---|
| `ProjectForm` | `visibility`, `owner` |
| `DatasetForm` | `visibility`, `project` |
| `SampleFormMixin` | `dataset` |
| `MeasurementFormMixin` | `dataset` |

`ProjectForm` and `DatasetForm` take the request as a `request` keyword, and the two mixins do the same. The [REST API serializers](rest-api.md) carry the same tuple in `manager_only_fields`.

```python
from django import forms

from fairdm.core.forms import ManagerOnlyFieldsMixin
from sediments.models import SedimentSample


class CoreForm(ManagerOnlyFieldsMixin, forms.ModelForm):
    manager_only_fields = ("dataset",)

    class Meta:
        model = SedimentSample
        fields = ["name", "dataset"]

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.withhold_manager_only_fields(request)
```
