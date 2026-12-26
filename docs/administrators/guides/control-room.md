# The control room

When pages are slow or a background task never finishes, you open the control room. It shows you whether Redis, the cache and the background workers behind your portal are working.

Several things your portal does happen out of sight. The cache keeps answers so pages load quickly, and a background worker runs the slow jobs, such as fetching a profile from ORCID or writing a backup, from a queue kept in Redis. When one of these stops, you see the symptom somewhere else: a sync that never updates, a backup that is never written, pages that crawl. In the control room you see each service on one screen, so you can tell which part is at fault before you call whoever runs the server.

## Opening it

You need a superuser account to open the control room, one that also carries the staff flag, as the account `createsuperuser` makes does. If you hold only a role, you are refused, because its pages show how the portal is wired and the arguments its background tasks were given.

In the administration interface, open **Dashboard** under **DJ Control Room**. You see one card for each panel.

## The panels

**Redis** shows you the keys in your portal's Redis database, with each key's value and how long it has left. It is read-only, so you can look at a key but not change, delete or expire it.

**Cache** shows you what your portal has cached, with each entry's value.

**Celery** shows you the background workers that are running, the queues and the tasks. When it lists no worker, nothing takes tasks from the queue, and syncs and backups wait until a worker starts.

When a service is down, you can still open its panel, and it tells you it cannot connect, so you know which part is at fault.

:::{admonition} Flushing the cache clears its whole Redis database
:class: warning

You can flush the cache from the cache panel, and doing so clears the whole Redis database the cache uses. The task queue and the task results are kept in other databases of the same Redis, so tasks waiting in the queue survive. If whoever deploys your portal points the queue at the cache's database, every waiting task is lost with it.
:::

## Scheduled tasks

You find the tasks that run on a timetable, such as the weekly refresh of profiles from ORCID and ROR and your portal's backups, under **Periodic Tasks**, then **Periodic tasks**. For each you see whether it is **Enabled**, its schedule and when it last ran. Untick **Enabled** to pause one rather than deleting it, because a deleted task FairDM ships is created again with its default schedule the next time the database is brought up to date.

The schedule runs only while your portal's scheduler is running beside the worker. If **Last Run Datetime** stays empty, or stops moving, it is not. Whoever deploys your portal sets up the backups and their schedule, as [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md) describes, and the weekly refresh is covered in [ORCID and ROR](orcid-and-ror.md#the-weekly-refresh).
