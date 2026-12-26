# Change who can open the control room

Every portal has the Django Control Room dashboard in its administration interface, with panels for Redis, the cache and Celery, and only superusers open it until the portal says otherwise. A portal changes that when the people who run it are not all superusers, or when a deployment shouldn't offer the dashboard at all.

You let a portal role open one panel, turn on Redis editing, remove the dashboard and add the development panels, where FairDM [keeps the operations dashboard for superusers](../../adr/0043-the-operations-dashboard-is-for-superusers-only.md) by default. It builds on [Permissions](../guides/permissions.md#portal-roles), because a group that opens a panel is usually a [portal role](../reference/portal-roles.md). Administrators [check the portal's services in the control room](../../administrators/how-to/check-the-portals-services-in-the-control-room.md), and these steps decide who gets there.

Each package reads its own settings dictionary, and the names are in the [settings reference](../../portal-developers/reference/settings.md#operations-dashboard). Assign a dictionary in the settings module after `fairdm.setup()`, the usual way to [change a setting](../../portal-developers/guides/settings.md#changing-a-setting). A dictionary you assign replaces FairDM's whole dictionary, so repeat `REQUIRE_SUPERUSER` and, for Redis, `INSTANCES`. A production portal whose dictionary has neither `REQUIRE_SUPERUSER: True` nor `ALLOWED_GROUPS` refuses to start with `fairdm.E802`, because the control-room package otherwise lets every staff account in.

## Give a group one panel

1. Replace `REQUIRE_SUPERUSER` with `ALLOWED_GROUPS` in the settings of that panel:

   ```{literalinclude} ../example/portal/control_room_group.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   ```

2. Leave `DJ_CONTROL_ROOM_SETTINGS` as it is. The dashboard stays limited to superusers, and the group opens the panel at its own address.

3. Make each member of the group staff. A panel opens only for an account whose staff flag is set, so a member of **Portal Administrator** who isn't staff is refused, and so is a superuser whose staff flag is cleared. Superusers who are staff open every panel whatever the groups say.

## Turn on Redis editing

1. Add a `features` dictionary to the Redis instance, and turn on only what you need:

   ```{literalinclude} ../example/portal/redis_editing.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   :start-at: DJ_REDIS_PANEL_SETTINGS
   ```

   Without `features` the panel only reads. Editing the Redis database changes the cache and the background-task queue under a running portal.

## Remove the dashboard

1. Take the control-room apps out of `INSTALLED_APPS`, and the routes go with them:

   ```{literalinclude} ../example/portal/no_control_room.py
   :language: python
   :caption: settings.py, after fairdm.setup()
   :start-at: CONTROL_ROOM_APPS
   ```

   The two development panels are in the set so that a development portal that installed them loses them too.

## Add the development panels

Two more panels list every URL pattern and every Django signal with its receivers. FairDM adds them ahead of the dashboard while `DJANGO_ENV=development`, and only when their packages are installed.

1. Add both packages to the project's development dependencies, never to `[project].dependencies`:

   ```toml
   [dependency-groups]
   dev = [
       "dj-urls-panel>=0.5,<1",
       "dj-signals-panel>=0.6,<1",
   ]
   ```

2. Install the group and start the portal with `DJANGO_ENV=development`.

3. Open the dashboard. Both panels now stand beside the others, under the same rule as them: superusers only.

Both panels show how the portal is wired, so they belong on a developer's machine and never on a deployed one. A portal that installs neither package, or runs under another `DJANGO_ENV`, has no such routes, and their addresses answer 404.

:::{admonition} The URL panel sends no requests
:class: warning

The URL panel can send a request to any pattern it lists, and the request runs on the server with the signed-in superuser's session. FairDM sets `ENABLE_TESTING` to `False` in `DJ_URLS_PANEL_SETTINGS`, so the panel still lists and describes the patterns and answers 403 to a request. Turn it on only in a development settings module of your own, and repeat `REQUIRE_SUPERUSER` when you replace the dictionary.
:::

## The result

Members of the group open the one panel at its address, and everyone else is refused as before. With the dashboard removed, the control room has no routes in the deployed portal. The agent interface stays off in every case: it needs `MCP_ENABLED`, a token and a user name in `DJ_CONTROL_ROOM_SETTINGS`, and FairDM sets none of them.
