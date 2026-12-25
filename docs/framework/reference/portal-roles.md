# Portal roles in code

Four portal roles are declared once in `fairdm.portal_roles`, installed into every portal when it migrates, guarded against deletion and renaming, and turned into object-level rights by one authentication backend.

What each role may do is in [Portal roles](../../administrators/reference/portal-roles.md), and why portal-wide rights belong to a role is in [ADR 0019](../../adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md).

[Permissions](../guides/permissions.md#portal-roles) teaches how roles fit the rest of access, and [Development accounts](../../portal-developers/reference/development-accounts.md) lists a sign-in for each role.

## `PortalRole`

{py:class}`~fairdm.portal_roles.PortalRole` is a `NamedTuple` that describes one role.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `name` | string | Required | The stored name of the role's `auth.Group`. |
| `label` | string or lazy string | Required | The display label, translated. |
| `permissions` | tuple of strings | `()` | The permissions the role declares, each as `app_label.codename`. |
| `covers_registered_types` | boolean | `False` | Whether the role also holds the permissions of every registered sample and measurement type. True for the Data Curator. |

```python
from fairdm.portal_roles import PortalRole

PortalRole(name="Curator", label="Curator", permissions=("dataset.view_dataset",))
```

## `PortalRoles`

{py:class}`~fairdm.portal_roles.PortalRoles` carries the declarations and the methods that read and install them. Every method is a class method.

| Attribute | Type | Holds |
|---|---|---|
| `PORTAL_ADMINISTRATOR` | `PortalRole` | Name `Portal Administrator`. |
| `DATA_CURATOR` | `PortalRole` | Name `Data Curator`, with `covers_registered_types` set. |
| `COMMUNITY_MANAGER` | `PortalRole` | Name `Community Manager`. |
| `DEVELOPER` | `PortalRole` | Name `Developer`, with no permissions. |
| `ROLES` | tuple of `PortalRole` | The four roles in declaration order, which every method follows. |
| `LEGACY_NAMES` | dictionary | Group names an earlier version used, each mapped to the shipped role it becomes: `Portal Administrators`, `Data Administrators` and `Developers`. |

| Method | Returns | What it does |
|---|---|---|
| {py:meth}`~fairdm.portal_roles.PortalRoles.shipped_names` `()` | list of strings | The stored names of the four roles, in declaration order. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.groups` `()` | `Group` queryset | The groups of the shipped roles. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.rights_carrying` `()` | list of strings | The names of the roles that hold at least one permission. Holding any of them gives access to the administration interface, and holding only `Developer` does not. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.is_held_by` `(user, role)` | boolean | True when the user is authenticated, active and in the group named `role.name`. False for a visitor, a deactivated account and a user in another role. A superuser in no group does not hold the role, because the check reads the group and never a Django permission. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.permissions_of` `(role)` | tuple of strings | Every permission the role holds in this portal: its declaration, and for a role with `covers_registered_types` the default permissions of every sample and measurement type in the registry. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.reaches_every_record` `(user, permission)` | boolean | True when the permission applies to every record for the user, listed on it or not: an active superuser, or someone who holds it through a shipped role. False for a permission granted straight to a person or held through a group a portal created. `permission` is `app_label.codename`. |
| {py:meth}`~fairdm.portal_roles.PortalRoles.reconcile` `()` | `None` | Installs the four roles. It renames a legacy group in place when its target name is free, so membership carries across, creates each role that is missing and sets each role's permissions to exactly `permissions_of(role)`. A permission removed by hand comes back and one added by hand goes. It never changes who is in a role. |

`reconcile` skips a declared permission that has no database row yet, because the app that defines it may not have migrated. A later run picks it up.

```pycon
>>> from fairdm.portal_roles import PortalRoles
>>> PortalRoles.shipped_names()
['Portal Administrator', 'Data Curator', 'Community Manager', 'Developer']
>>> PortalRoles.rights_carrying()
['Portal Administrator', 'Data Curator', 'Community Manager']
>>> PortalRoles.is_held_by(person, PortalRoles.COMMUNITY_MANAGER)
False
```

## Installation

`FairDMConfig.ready()` connects `PortalRoles.reconcile` to Django's `post_migrate` signal with `dispatch_uid="fairdm.reconcile_portal_roles"`. It is connected with no sender, so it runs after the migration of every app, and a run that comes before a later app's permissions exist is followed by one that finds them. `manage.py migrate` therefore installs the roles, and the deploy check `fairdm.E500` reports a portal where one is missing, as [Configuration checks](../../administrators/reference/configuration-checks.md) lists.

## Protecting the role groups

`ContributorsConfig.ready()` connects two receivers to `auth.Group`. Both raise `ValidationError`.

| Receiver | Signal | `dispatch_uid` | Refuses |
|---|---|---|---|
| `refuse_shipped_role_deletion` | `pre_delete` | `contributors.refuse_shipped_role_deletion` | Deleting a group named like a shipped role, including through a queryset delete. |
| `refuse_shipped_role_rename` | `pre_save` | `contributors.refuse_shipped_role_rename` | Renaming a shipped role. A new group, including one `reconcile` creates, passes. |

The messages are `FairDM requires the "<name>" role and refuses to delete it.` and `FairDM requires the "<name>" role and refuses to rename it.`

## `PortalRolePermissionBackend`

{py:class}`~fairdm.permissions.PortalRolePermissionBackend` is last in `AUTHENTICATION_BACKENDS`. A role's permissions are declared at the model level and Django answers `False` to every object-level question about a model-level permission, so this backend derives the object-level answer from role membership.

`has_perm(user_obj, perm, obj=None)` returns true only when all of these hold:

- `obj` is not `None`. It never answers the model-level question.
- `perm` is not `contributors.manage_organization` or `manage_organization`, which a current owner affiliation decides and nothing else.
- `PortalRoles.reaches_every_record(user_obj, perm)` is true.

A permission granted straight to a person, or through a group a portal created, gives no right on any individual record. The answer applies to every instance of the model.

```python
person.has_perm("dataset.change_dataset", dataset)
```

## Administration site

| Name | Module | What it does |
|---|---|---|
| {py:class}`~fairdm.contrib.admin.sites.CustomAdminSite` | `fairdm.contrib.admin.sites` | The default admin site. `has_permission(request)` is true for an active user who is staff or holds a rights-carrying role. Nothing is stored on the person and no `is_staff` flag is set. |
| {py:class}`~fairdm.contrib.admin.sites.PortalAdminAuthenticationForm` | `fairdm.contrib.admin.sites` | The admin login form. `confirm_login_allowed(user)` admits staff and holders of a rights-carrying role, where Django's own form refuses anyone without `is_staff`. |

Removing someone from their last rights-carrying role closes the administration interface to them again.

## `TeamView`

{py:class}`~fairdm.contrib.contributors.views.team.TeamView` renders the Team page of the Community menu, at `community/team/` under the URL name `team`. It lists each shipped role with the active people who hold it, in declaration order, and leaves out a role nobody holds. It shows portal roles only, because a role on a contribution is credit on a record and is never shown. The page is public, and what it lists is not configurable.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `template_name` | string | `contributors/team.html` | The page template. |
| `list_item_template` | string | `contributors/contributor_card.html` | The template that draws one holder, which receives the person as `object`. |
| `grid_config` | dictionary | `{"cols": 1, "md": 2, "lg": 4, "gap": 4}` | The grid the holders are laid out in. |
| `page_title` | lazy string | "Portal Team" | The page title. |
| `page_lead` | lazy string | A fixed text | The text under the title. |
| `page_info` | dictionary | A fixed `text` | The information text. |
| `page_info_actions` | list of dictionaries | One link, "About portal roles" | The actions beside the information text. |

| Method | Returns | What it does |
|---|---|---|
| {py:meth}`~fairdm.contrib.contributors.views.team.TeamView.get_roles` `()` | list of `{"role": PortalRole, "holders": [Person]}` | One entry per role that has active holders, in declaration order, in two queries however many roles or holders there are. The holders are ordered by name and prefetched with `for_cards()`. |
| {py:meth}`~fairdm.contrib.contributors.views.team.TeamView.get_context_data` `(**kwargs)` | dictionary | Adds `roles`, `list_item_template` and `grid_config`. |

```python
from fairdm.contrib.contributors.views.team import TeamView


class PortalTeamView(TeamView):
    grid_config = {"cols": 1, "md": 3, "lg": 3, "gap": 6}
```

[Define a portal role of your own](../how-to/define-a-portal-role-of-your-own.md) covers a role that this page does not list.
