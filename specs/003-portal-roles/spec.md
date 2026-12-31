# FS-003: Portal roles

**Serves**: G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup), G16 (A research group with no operations staff can deploy and run its own portal)

Running a portal takes a small team, and FairDM gives it the four roles a research portal needs: the Portal Administrator, who runs the portal; the Data Curator, who looks after the data; the Community Manager, who looks after the people; and the Developer, who builds and maintains it. Each role is a Django group with an exact list of permissions. The roles arrive in every portal without setup, are restored every time the database is brought up to date, cannot be deleted or renamed, and stop a production portal from starting if one is missing. Every decision about what a role holder may do goes through the permission system or `PortalRoles`. A public Team page names who holds each role, so a visitor can see who is responsible for what and the people who built the portal are credited.

A portal role is portal-wide. It is not a contribution role, which records credit on a record, and it is not a level on one record (FS-008). The two add together without either changing the other.

## User stories

### US-1 — A developer brings up a portal with the four roles already installed — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer installs FairDM and runs `migrate`. The four roles are there, each with the rights its job needs. Nobody invents a role or ticks boxes to get to a working start. A portal that predates the roles gains them on its next `migrate`, and the people already in its old groups keep their rights.

**Acceptance scenarios**

1. **Given** an empty database, **When** `migrate` runs, **Then** the Portal Administrator, Data Curator, Community Manager and Developer roles exist and each holds exactly the permissions declared for it.
2. **Given** a portal whose roles are installed, **When** `migrate` runs again, **Then** nothing changes and no role is duplicated.
3. **Given** a portal set up with the old `Portal Administrators`, `Data Administrators` and `Developers` groups, **When** `migrate` runs, **Then** each is renamed to its role in place, its members stay in it and nobody's rights are reduced.
4. **Given** a shipped role whose permissions were edited in the administration interface, **When** `migrate` runs, **Then** its permissions are set back to exactly the declared list, and its members are unchanged.
5. **Given** a portal that registers a new sample or measurement type, **When** `migrate` runs, **Then** the Data Curator holds that type's view, add, change and delete permissions.

### US-2 — A Portal Administrator gives people portal roles — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The Portal Administrator opens a person in the administration interface and adds them to, or removes them from, any role in the **Groups** field. They also change the portal's identity and its governing authority. They cannot change what any role may do.

**Acceptance scenarios**

1. **Given** a Portal Administrator, **When** they open a person in the administration interface, **Then** they can add the person to any role or remove them from it, the **Groups** field offers the four roles and no group the portal made for itself, and a group of the portal's own that the person already belongs to stays when the page is saved. **Given** a superuser, **Then** every group is offered.
2. **Given** a Portal Administrator, **When** they open the portal identity and the authority, **Then** they can change them.
3. **Given** a Portal Administrator, **When** they open a group, **Then** they can view it and cannot change its permissions.
4. **Given** a person given only the Developer role, **When** they try to reach the administration interface, **Then** they are refused, and they hold the rights of any signed-in person.
5. **Given** a person given both the Data Curator and Community Manager roles, **When** their rights are assessed, **Then** they hold everything either role holds.
6. **Given** a person removed from every role that carries rights, **When** they next make a request, **Then** the administration interface is closed to them, unless they are marked as staff.
7. **Given** a role holder whose account is deactivated, **When** their rights are assessed, **Then** they hold nothing through the role.
8. **Given** a Portal Administrator who does not hold the Community Manager role, **When** they select people in the **Users** list or open the merge page, **Then** they are offered neither the merge nor the invitation action and the merge page refuses them. **Given** they are given the Community Manager role as well, **Then** they can merge and invite.

### US-3 — A Data Curator looks after any record in the portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The Data Curator helps a research team that has got stuck. They can reach the administration interface, see every project, dataset, sample and measurement in the portal including private ones, and correct any of them, whoever created it.

**Acceptance scenarios**

1. **Given** a Data Curator, **When** they open the administration interface, **Then** they reach it and can view, add, change and delete any project, dataset, sample or measurement, and its descriptions, dates and identifiers, whoever created it and whether or not it is private.
2. **Given** a Data Curator and another team's private dataset, **When** they open the dataset's pages in the portal, **Then** they are let in without being credited on it.
3. **Given** a Data Curator, **When** they import data into a dataset or publish it, **Then** they are allowed.
4. **Given** a Data Curator who corrects a record belonging to somebody else, **When** a reader views the record, **Then** nothing on it marks the change as a curator's.
5. **Given** a person holding `dataset.change_dataset` granted directly, or through a group the portal made itself, **When** they open a private dataset's pages, **Then** they are refused: only a shipped role's permissions reach every record.

### US-4 — A Community Manager looks after the portal's people — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The Community Manager looks after accounts, unclaimed and duplicate profiles, organisations and affiliations. They hold nothing over the research records.

**Acceptance scenarios**

1. **Given** a Community Manager, **When** they open the administration interface, **Then** they can view and change people, organisations, affiliations and contributions.
2. **Given** a Community Manager, **When** they select a person in the **Users** list, **Then** they are offered the merge and invitation actions and can carry them out. No other role, and no staff member without the Community Manager role, is offered them, whatever permissions they hold. A superuser is offered them.
3. **Given** a Community Manager, **When** they change an ordinary member, **Then** they can change the email address and deactivate or reactivate the account with **Active**, including an account somebody signs in to, and they cannot see or set `is_superuser`, `is_staff`, `password` or the person's groups. Each change of address, deactivation and reactivation is written to the activity history, naming who did it and on whom, and one that cannot be recorded is not made. Only a superuser sets a person's password.
5. **Given** a Community Manager or Portal Administrator, **When** they open or post a change to a superuser, another holder of a shipped role or their own account, **Then** a superuser's page and their own are read-only to them and a post is refused, so none of the person's fields, groups or `is_active` change. On another role holder's page a Portal Administrator changes the roles alone and every other field is read-only, and a Community Manager changes nothing. A superuser may change any of them.
4. **Given** a Community Manager, **When** they try to change a project, dataset, sample or measurement, or to delete a person, **Then** they are refused.

### US-5 — A developer cannot lose a shipped role by accident — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer, signed in as a superuser and tidying up the administration interface, tries to delete or rename a role. The portal refuses and says why. If a role goes missing some other way, a production portal does not start with a gap in the set, and the failure names what is missing.

**Acceptance scenarios**

1. **Given** a shipped role, **When** anybody tries to delete it, in the administration interface or through the ORM, **Then** the deletion is refused with `FairDM requires the "<role>" role and refuses to delete it.`, and the role and its members remain.
2. **Given** a shipped role, **When** anybody tries to rename it, **Then** the rename is refused with a message in the same form.
3. **Given** a group the portal made for itself, **When** somebody deletes or renames it, **Then** it is deleted or renamed.
4. **Given** the production baseline in force and a migrated database missing a shipped role, **When** the portal starts, **Then** it refuses with `fairdm.E500` naming every missing role.
5. **Given** the same database under `DJANGO_ENV=development`, **When** the portal starts, **Then** it starts, and `manage.py check --deploy` reports `fairdm.E500`.
6. **Given** a database that has never been migrated, or a production portal upgrading to a version that adds the roles, **When** `migrate` or one of the upgrade commands that run before it is run, **Then** the missing roles never stop it.

### US-6 — A user sees who runs the portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A visitor wants to know who is behind the portal: who is in charge, who looks after the data, who to talk to about an account, and who built it. The Team page names them, grouped by role.

**Acceptance scenarios**

1. **Given** people holding portal roles, **When** a visitor who is not signed in opens the Team page, **Then** they see each role with its active holders, in the order Portal Administrator, Data Curator, Community Manager, Developer.
2. **Given** the main navigation, **When** a visitor looks under Community, **Then** Team is there beside People and Organizations.
3. **Given** a person who holds two roles, **When** the page renders, **Then** they appear under each.
4. **Given** a role nobody holds, or held only by deactivated accounts, **When** the page renders, **Then** the role is left out rather than shown empty.
5. **Given** a person on the page, **When** a visitor reads their entry, **Then** they see the person's name and can reach their public profile, and no email address is shown.
6. **Given** a person credited on projects and datasets but holding no portal role, **When** the page renders, **Then** they are not on it.

## Behaviour

### The roles

Declared once in `fairdm/portal_roles.py` as `PortalRole` tuples (`name`, `label`, `permissions`, `covers_registered_types`) on `PortalRoles`, in the order below. Each permission is an explicit `app_label.codename`, and a test pins each list exactly.

| Role | Permissions | Reaches the admin |
|---|---|---|
| Portal Administrator | `auth.view_group`, `contributors.view_person`, `contributors.change_person`, `contributors.view_withheldprofile`, `identity.change_identity`, `identity.view_authority`, `identity.change_authority` | Yes |
| Data Curator | View, add, change and delete on projects, datasets, samples and measurements and on each one's descriptions, dates and identifiers; sample relations; contributions; literature items; `dataset.import_data`; and, read from the registry, every registered sample and measurement type | Yes |
| Community Manager | View and change on people, organisations, affiliations and contributions; view on withheld profiles | Yes |
| Developer | None | No |

Merging people and sending invitations belong to the Community Manager alone. The actions are offered, and the merge page opens, only to an active holder of the Community Manager role (`PortalRoles.is_held_by`), whatever other roles or permissions a person holds, and to a superuser, who holds everything. The Portal Administrator holds `contributors.change_person` so that it can edit a person's roles, and that permission does not open merging or invitations. A Portal Administrator who needs to merge people or send invitations is given the Community Manager role as well.

The Portal Administrator holds no right to change a group, so no role can rewrite what a role may do. The Community Manager holds no right to delete a person record and nothing over the four core records. A superuser holds everything and is not a role: it is the deployer's account, and the documentation says not to hand it out in place of the Portal Administrator role.

### Installation

`FairDMConfig` connects `PortalRoles.reconcile()` to `post_migrate` with no sender, so it runs after every app's permissions exist. It renames each legacy group (`Portal Administrators`, `Data Administrators`, `Developers`) in place when its target name is free, creates any missing role, and sets each role's permissions to exactly `PortalRoles.permissions_of(role)`. A declared permission with no row yet is skipped, and a later pass converges. Membership is never touched, and no other group is looked at. A portal that wants a different split of rights declares its own group; a change to a shipped role's permissions does not survive the next `migrate`.

### How rights reach records

`PortalRolePermissionBackend` (`fairdm/permissions.py`) answers object-level questions through `PortalRoles.reaches_every_record()`: yes for an active superuser, and for a permission held through one of the four shipped roles. A permission granted straight to a person or through a portal's own group gives no right on any record. `contributors.manage_organization` is never answered here, because it comes only from a current owner affiliation (FS-005). The record lists and choice lists read the same rule, so nobody is listed a record whose page refuses them. No per-record permission row is written.

Code that needs a person's role reads it with `PortalRoles.is_held_by(user, role)`, which looks at an active person's group membership, or `PortalRoles.rights_carrying()` or `PortalRoles.groups()`. Nothing else matches a group name. Pages that belong to one role ask for the role, not for a permission it happens to hold: who may edit a profile in the portal (FS-004, FS-005, ADR 0024), the requests-to-review page (FS-006) and its menu entry, and the merge and invitation actions.

### The administration interface

`CustomAdminSite.has_permission()` and its sign-in form admit an active person who is marked as staff or holds a role in `PortalRoles.rights_carrying()`. What they see inside depends on each section's view permission. The Person form drops `is_superuser`, `is_staff` and `password` for anyone but a superuser, and `groups` for anyone without `auth.view_group`. The one rule for who may act on a person is `Person.may_be_cared_for_by(user)`: an active superuser, or an active Community Manager or Portal Administrator acting on someone who is not a superuser, not the holder of a shipped role and not themselves. `UserAdmin.has_change_permission`, `Person.is_editable_by`, `Person.account_may_be_changed_by` and `PortalRolePermissionBackend` all ask it. Every account-care action is announced through `AccountCare.record` in the transaction of the action, and the activity addon listens (ADR 0021). On a superuser and on themselves, `UserAdmin` shows the page read-only to a Community Manager or Portal Administrator. On another role holder it does the same except for `groups`, which a Portal Administrator changes (`UserAdmin._may_change_roles_only`). Setting a password (`UserAdmin.user_change_password`) is a superuser's alone. Beyond that, it shows `email` and the email address list read-only to anyone but a superuser where `account_may_be_changed_by` refuses. The merge and invitation actions, and the merge view, require an active superuser or the Community Manager role (`UserAdmin._may_manage_persons`), and the merge view discards a person only where `Person.may_be_cared_for_by` allows it (FS-006). The **Groups** field, for anyone but a superuser, offers the shipped roles alone (`PortalRoles.groups()`, applied in `UserAdmin.formfield_for_manytomany` and in the group autocomplete of `ShippedRoleGroupAdmin.get_search_results`), and `UserAdmin.save_related` puts back the person's other groups after the form is saved.

### Protection

`pre_delete` and `pre_save` receivers on `Group` (`refuse_shipped_role_deletion`, `refuse_shipped_role_rename` in `fairdm/contrib/contributors/receivers.py`) refuse to delete or rename a shipped role through the ORM, including a queryset delete. `ShippedRoleGroupAdmin` hides the delete action for a shipped role and turns a rename into a field error with the same message. Raw SQL is not guarded; the next `migrate` restores what it removes.

`fairdm.E500` (`check_portal_roles_present`) is a deploy check tagged `web_start` (FS-001), which the image's `web` start runs once after `migrate`. It stands down while `migrate`, `upgrade_literature`, `upgrade_vocabularies` or `sync_vocabularies` runs, and reports nothing when the group table cannot be read.

### The Team page

`TeamView` at `/community/team/` (URL name `team`), in the Community group of the main navigation. It lists active holders of each shipped role in declaration order, by name, with the shared contributor card linking to the public profile. It leaves out a role with no active holder, shows no email address and no contribution roles, and runs a fixed number of queries however many holders there are. `Person.portal_roles` gives the labels of the roles an active person holds, for other pages.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Three roles that carry rights, plus one that carries none.** Looking after people is a different job from looking after records. The Developer role exists so the people who build a portal are named on its team (docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md).
- **A role is a set of permissions, and name matching is gone.** The old `"Data Administrators"` tests and `Person.is_data_admin` were invisible to `has_perm`. Membership of a shipped role is read only through `PortalRoles` (ADR 0019, ADR 0024).
- **Only a shipped role's rights reach every record.** A wider rule reopened a guard on private records' pages (ADR 0019).
- **Rights are restored on every update; membership never is.** A portal wanting a different split makes its own group. This replaces the opt-out in docs/adr/0021-claims-and-merges-belong-to-a-named-role.md.
- **A missing role is answered four ways:** refuse the deletion, restore on `migrate`, refuse to start in production, report on demand in development, and never block `migrate` (docs/adr/0020-a-missing-role-is-answered-four-ways.md).
- **Claims and merges belong to the Community Manager, not to superusers.** A role given deliberately to a named person is not the staff flag the old rule guarded against (ADR 0021).
- **Only the Community Manager merges people and sends invitations** (ruled 2026-12-16). Holding `contributors.change_person` is not enough. A Portal Administrator who needs to do this is given the Community Manager role too, since a person can hold several roles. A superuser keeps both.
- **The community runs account care, not the superuser** (ruled 2026-12-30). A Community Manager or Portal Administrator changes the email, deactivates and merges ordinary members' accounts, accounts people sign in to included. Three narrow safeguards go with that: no acting on a superuser or another role holder, no acting for their own benefit, and every action in the activity history (ADR 0021).
- **A shipped role is decided by group membership.** Whether a person holds a role is membership of its group and nothing else. Removing a permission from the group narrows what the role may do until the next migration, when `reconcile()` restores it (ADR 0021).
- **A Portal Administrator gives people the four roles and no other group.** A group a portal makes for itself can hold any permission, `auth.change_permission` included, so giving one is a superuser's decision.
- **The Portal Administrator assigns roles on the person's record**, holding `auth.view_group` and no right to change a group.
- **The Person form is narrowed**, so the right to change a person is not a route to superuser or into another role.
- **Curator edits are not marked.** The curator acts on the team's behalf.
- **The Team page lists active holders only**, because naming a departed volunteer tells a visitor something untrue.
- **No Reviewer role and no announcement right** until the features that need them exist.
- **The module is `portal_roles`**, because "role" already means a contribution role.

## Out of scope

- Development accounts for each role and the `fairdm.E501` check: FS-024.
- Rights a person gets on one record (contribution levels, the record's creator, staff stepping in): FS-008.
- Who may edit a person's or an organisation's profile in the portal: FS-004 and FS-005.
- Claiming, invitations, merging and the community manager's review page: FS-006.
- The portal identity and authority pages: FS-002.
- The operations control room, which is for superusers only: FS-023.
- A reviewer role for a checked publication process: FS-016, when that process exists.
- Announcements and the contact form's recipients.

## Code

- `fairdm/portal_roles.py` (`PortalRole`, `PortalRoles`)
- `fairdm/permissions.py` (`PortalRolePermissionBackend`), `fairdm/conf/settings/auth.py`
- `fairdm/apps.py` (the `post_migrate` connection)
- `fairdm/conf/checks.py` (`check_portal_roles_present`, `fairdm.E500`)
- `fairdm/contrib/contributors/receivers.py`, `fairdm/contrib/contributors/apps.py`
- `fairdm/contrib/admin/sites.py` (`CustomAdminSite`, `PortalAdminAuthenticationForm`), `fairdm/contrib/admin/admin.py` (`ShippedRoleGroupAdmin`)
- `fairdm/contrib/contributors/admin.py` (the Person form, merge and invitation actions)
- `fairdm/contrib/contributors/views/team.py` (`TeamView`), `fairdm/contrib/contributors/urls.py`, `fairdm/menus.py`, `contributors/team.html`
- Docs: `docs/administrators/guides/portal-roles.md`, `docs/administrators/guides/portal-roles.md`, `docs/framework/reference/portal-roles.md`, `docs/framework/how-to/define-a-portal-role-of-your-own.md`, `docs/users/community/team.md`, `CONTEXT.md` ("Roles")
- ADRs 0019, 0020, 0021, 0024
