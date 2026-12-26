# Define a portal role of your own

A portal role is a group whose permissions FairDM keeps exactly as declared, and a community whose split of rights differs from the four FairDM ships can declare a fifth.

You add a role that is installed on every `migrate`, and you give it to a person. It builds on [Permissions](../guides/permissions.md#portal-roles), which explains what a role adds to a person's level on a record. The example is the sediment cores portal, which wants a **Core Librarian** who may see and change loans in the loans addon without being credited on any sample.

Never edit the permissions of a shipped role. `PortalRoles.reconcile()` puts them back on the next `migrate`, because the rights of those roles belong to FairDM's definition of them.

## Declare the role

1. Declare the role as a `PortalRole` in your app, with a name no shipped role uses and each permission as `app_label.codename`. Beside it, write the function that installs it. The function creates the group and sets its permissions to exactly the declaration, and never touches who is in the group:

   ```{literalinclude} ../example/cores/roles.py
   :language: python
   :caption: cores/roles.py
   ```

   A declared permission whose row doesn't exist yet is left out of the query, so an early run finds fewer permissions. A portal's apps load before some of the apps whose permissions a role names, and a later run in the same `migrate` finds the rest.

2. Connect the function to `post_migrate` with no sender, as FairDM does for its own roles:

   ```{literalinclude} ../example/cores/apps.py
   :language: python
   :caption: cores/apps.py
   ```

3. Run the migrations:

   ```bash
   docker compose exec django python manage.py migrate
   ```

## Assign the role

1. A superuser opens the person's page in the administration interface, adds **Core Librarian** to the **Groups** field and saves. Anyone else is offered the shipped roles only, because a portal's own group can hold any permission.

2. To do it in code, add the person to the group:

   ```pycon
   >>> from django.contrib.auth.models import Group
   >>> person.groups.add(Group.objects.get(name="Core Librarian"))
   ```

3. To ask whether a person holds the role, ask `PortalRoles.is_held_by` with your own `PortalRole`:

   ```pycon
   >>> from cores.roles import CORE_LIBRARIAN
   >>> from fairdm.portal_roles import PortalRoles
   >>> PortalRoles.is_held_by(person, CORE_LIBRARIAN)
   True
   ```

   To ask what a person may do, ask `person.has_perm("loans.change_loan")` and never branch on a role name.

## The result

The **Core Librarian** group exists after every `migrate`, with exactly the permissions you declared. A person who holds it has the permissions of the group wherever Django asks a model-wide question, so `person.has_perm("loans.change_loan")` is `True`. A group of your own does not get what the shipped roles get:

- **No right on individual records.** `PortalRoles.reaches_every_record(person, "loans.change_loan")` is `False`, because the backend that carries a permission to every record answers only for the four shipped roles. To give a person rights on one record, [credit them on it at a level](../guides/contributors-and-credit.md).
- **No administration interface.** Only the roles in `PortalRoles.rights_carrying()` open it, and the Core Librarian is not one.
- **No place on the Team page**, which lists the shipped roles.

The role is the unit of portal-wide rights, [a decision recorded in ADR 0019](../../adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md), and the [portal roles reference](../reference/portal-roles.md) holds the classes and functions that read it.
