# Portal roles in code

One declaration of four roles gives every portal the same groups, rights and guard against deleting them.

The four portal roles are declared once in `fairdm.portal_roles`, installed into every portal when it migrates, guarded against deletion and renaming, and turned into object-level rights by one authentication backend. Portal-wide rights belong to a role for [a recorded reason](../../adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md), and what each role may do is written for [administrators](../../administrators/guides/portal-roles.md). Roles sit beside [record-level access](../guides/permissions.md#portal-roles), and a development portal has a [sign-in for each role](../../portal-developers/reference/development-accounts.md).

## The role type

{py:class}`~fairdm.portal_roles.PortalRole` is a `NamedTuple` that describes one role.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `name` | string | Required | The stored name of the role's `auth.Group`. |
| `label` | string or lazy string | Required | The display label, translated. |
| `permissions` | tuple of strings | `()` | The permissions the role declares, each as `app_label.codename`. |
| `covers_registered_types` | boolean | `False` | Whether the role also holds the permissions of every registered sample and measurement type. True for the Data Curator. |

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def declare_a_role(
:end-before: def read_the_roles(
```

## The role catalogue

{py:class}`~fairdm.portal_roles.PortalRoles` carries the four declarations and the methods that read and install them. Every method is a class method.

| Attribute | Type | Holds |
|---|---|---|
| `PORTAL_ADMINISTRATOR` | `PortalRole` | Name `Portal Administrator`. |
| `DATA_CURATOR` | `PortalRole` | Name `Data Curator`, with `covers_registered_types` set. |
| `COMMUNITY_MANAGER` | `PortalRole` | Name `Community Manager`. |
| `DEVELOPER` | `PortalRole` | Name `Developer`, with no permissions. |
| `ROLES` | tuple of `PortalRole` | The four roles in declaration order, which every method follows. |
| `LEGACY_NAMES` | dictionary | Group names an earlier version used, each mapped to the shipped role it becomes: `Portal Administrators`, `Data Administrators` and `Developers`. |

### {py:meth}`~fairdm.portal_roles.PortalRoles.shipped_names`

- **Signature**: `shipped_names()`
- **What it does**: Lists the stored names of the four roles, in declaration order.
- **Returns**: A list of strings.

### {py:meth}`~fairdm.portal_roles.PortalRoles.groups`

- **Signature**: `groups()`
- **What it does**: Finds the groups of the shipped roles.
- **Returns**: A `Group` queryset.

### {py:meth}`~fairdm.portal_roles.PortalRoles.rights_carrying`

- **Signature**: `rights_carrying()`
- **What it does**: Names the roles that hold at least one permission. Holding any of them gives access to the administration interface, and holding only `Developer` does not.
- **Returns**: A list of strings.

### {py:meth}`~fairdm.portal_roles.PortalRoles.is_held_by`

- **Signature**: `is_held_by(user, role)`
- **What it does**: Reads the group named `role.name`. A superuser in no group does not hold the role, because the check reads the group and never a Django permission.
- **Accepts**: A user, which may be anonymous, and a `PortalRole`.
- **Returns**: `True` when the user is authenticated, active and in the group, and `False` for a visitor, a deactivated account and a user in another role.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def read_the_roles(
:end-before: def read_the_permissions(
```

### {py:meth}`~fairdm.portal_roles.PortalRoles.holds_any`

- **Signature**: `holds_any(user)`
- **What it does**: Says whether the user is in the group of any shipped role. Membership alone decides. The permissions in the group are not read, so removing one narrows what the role may do, not whether the person holds it, until the next migration, when `reconcile()` restores it.
- **Accepts**: A user.
- **Returns**: A boolean.

### {py:meth}`~fairdm.portal_roles.PortalRoles.cares_for_accounts`

- **Signature**: `cares_for_accounts(user)`
- **What it does**: Says whether the user is an active Community Manager or Portal Administrator, the two roles that look after other people's accounts.
- **Accepts**: A user, which may be anonymous.
- **Returns**: A boolean.

### {py:meth}`~fairdm.portal_roles.PortalRoles.permissions_of`

- **Signature**: `permissions_of(role)`
- **What it does**: Gathers every permission the role holds in this portal: its declaration, and for a role with `covers_registered_types` the default permissions of every sample and measurement type in the registry.
- **Accepts**: A `PortalRole`.
- **Returns**: A tuple of strings.

### {py:meth}`~fairdm.portal_roles.PortalRoles.reaches_every_record`

- **Signature**: `reaches_every_record(user, permission)`
- **What it does**: Decides whether the permission applies to every record for the user, listed on it or not: an active superuser, or someone who holds it through a shipped role. A permission granted straight to a person, or held through a group a portal created, does not.
- **Accepts**: A user and a permission as `app_label.codename`.
- **Returns**: A boolean.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def read_the_permissions(
:end-before: def install_the_roles(
```

### {py:meth}`~fairdm.portal_roles.PortalRoles.reconcile`

- **Signature**: `reconcile()`
- **What it does**: Installs the four roles. It renames a legacy group in place when its target name is free, so membership carries across, creates each role that is missing and sets each role's permissions to exactly `permissions_of(role)`. A permission removed by hand comes back and one added by hand goes. It never changes who is in a role. It skips a declared permission that has no database row yet, because the app that defines it may not have migrated, and a later run picks it up.
- **Returns**: `None`.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def install_the_roles(
:end-before: def ask_about_a_record(
```

## Installation

`FairDMConfig.ready()` connects `PortalRoles.reconcile` to Django's `post_migrate` signal with `dispatch_uid="fairdm.reconcile_portal_roles"`. It is connected with no sender, so it runs after the migration of every app, and a run that comes before a later app's permissions exist is followed by one that finds them. `manage.py migrate` therefore installs the roles, and the deploy check `fairdm.E500` reports a portal where one is missing, one of the [configuration checks](../../administrators/reference/configuration-checks.md).

## Protecting the role groups

`ContributorsConfig.ready()` connects two receivers to `auth.Group`. Both raise `ValidationError`.

| Receiver | Signal | `dispatch_uid` | Refuses |
|---|---|---|---|
| `refuse_shipped_role_deletion` | `pre_delete` | `contributors.refuse_shipped_role_deletion` | Deleting a group named like a shipped role, including through a queryset delete. |
| `refuse_shipped_role_rename` | `pre_save` | `contributors.refuse_shipped_role_rename` | Renaming a shipped role. A new group, including one `reconcile` creates, passes. |

The messages are `FairDM requires the "<name>" role and refuses to delete it.` and `FairDM requires the "<name>" role and refuses to rename it.`

## The permission backend

{py:class}`~fairdm.backends.PortalRolePermissionBackend` is last in `AUTHENTICATION_BACKENDS`. A role's permissions are declared at the model level and Django answers `False` to every object-level question about a model-level permission, so this backend derives the object-level answer from role membership.

### {py:meth}`~fairdm.backends.PortalRolePermissionBackend.has_perm`

- **Signature**: `has_perm(user_obj, perm, obj=None)`
- **Default**: `obj` is `None`.
- **What it does**: Answers true only when `obj` is not `None`, `perm` is not `contributors.manage_organization` or `manage_organization` (which a current owner affiliation decides and nothing else), and `PortalRoles.reaches_every_record(user_obj, perm)` is true. A permission granted straight to a person, or through a group a portal created, gives no right on any individual record. The answer applies to every instance of the model.
- **Accepts**: A user, a permission as `app_label.codename` and a record.
- **Returns**: A boolean.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def ask_about_a_record(
:end-before: def may_open_the_admin(
```

## Administration site

The administration interface opens to the holders of a rights-carrying role, and removing someone from their last such role closes it to them again.

### {py:class}`~fairdm.contrib.admin.sites.CustomAdminSite`

- **Signature**: `has_permission(request)`
- **What it does**: Is the default admin site. Nothing is stored on the person and no `is_staff` flag is set.
- **Returns**: `True` for an active user who is staff or holds a rights-carrying role.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def may_open_the_admin(
:end-before: def may_sign_in_to_the_admin(
```

### {py:class}`~fairdm.contrib.admin.sites.PortalAdminAuthenticationForm`

- **Signature**: `confirm_login_allowed(user)`
- **What it does**: Is the admin login form. It admits staff and holders of a rights-carrying role, where Django's own form refuses anyone without `is_staff`.
- **Accepts**: A user.
- **Raises**: `ValidationError` for anyone it does not admit.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def may_sign_in_to_the_admin(
:end-before: def a_team_page_with_three_columns(
```

## The team page

{py:class}`~fairdm.contributors.views.team.TeamView` renders the Team page of the Community menu, at `community/team/` under the URL name `team`. It lists each shipped role with the active people who hold it, in declaration order, and leaves out a role nobody holds. It shows portal roles only, because a role on a contribution is credit on a record and is never shown. The page is public, and what it lists is not configurable.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `template_name` | string | `contributors/team.html` | The page template. |
| `list_item_template` | string | `contributors/contributor_card.html` | The template that draws one holder, which receives the person as `object`. |
| `grid_config` | dictionary | `{"cols": 1, "md": 2, "lg": 4, "gap": 4}` | The grid the holders are laid out in. |
| `page_title` | lazy string | "Portal Team" | The page title. |
| `page_lead` | lazy string | A fixed text | The text under the title. |
| `page_info` | dictionary | A fixed `text` | The information text. |
| `page_info_actions` | list of dictionaries | One link, "About portal roles" | The actions beside the information text. |

### {py:meth}`~fairdm.contributors.views.team.TeamView.get_roles`

- **Signature**: `get_roles()`
- **What it does**: Gives one entry per role that has active holders, in declaration order, in two queries however many roles or holders there are. The holders are ordered by name and prefetched with `for_cards()`.
- **Returns**: A list of `{"role": PortalRole, "holders": [Person]}`.

### {py:meth}`~fairdm.contributors.views.team.TeamView.get_context_data`

- **Signature**: `get_context_data(**kwargs)`
- **What it does**: Adds `roles`, `list_item_template` and `grid_config`.
- **Returns**: A dictionary.

```{literalinclude} ../example/reference/portal_roles.py
:language: python
:caption: reference/portal_roles.py
:start-at: def a_team_page_with_three_columns(
```

A portal can [define a portal role of its own](../how-to/define-a-portal-role-of-your-own.md) beyond the four above.
