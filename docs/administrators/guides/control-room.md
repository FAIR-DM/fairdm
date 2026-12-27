# The control room

When pages are slow or a background task never finishes, you open the control room. It shows you whether Redis, the cache and the background workers behind your portal are working.

Several things your portal does happen out of sight. The cache keeps answers so pages load quickly, and a background worker runs the slow jobs, such as fetching a profile from ORCID or writing a backup, from a queue kept in Redis. When one of these stops, you see the symptom somewhere else: a sync that never updates, a backup that is never written, pages that crawl. In the control room you see each service on one screen, so you can tell which part is at fault before you call whoever runs the server.

## Open it

Only a superuser who also carries the staff flag, as the account `createsuperuser` makes does, opens the control room. If you hold only a role, such as Portal Administrator, you don't see it, and its address answers "Access Denied." Its pages show how the portal is wired and the arguments its background tasks were given, so a role doesn't reach them.

In the administration interface, open **DJ Control Room**, then **Dashboard**. You see one card for each panel, each with **View panel**.

## Read the panels

Open **Redis Panel** to see your portal's Redis. Its status reads "Connected" when your portal reaches it, and you can look at the keys it holds. You can't change, delete or expire one, because editing is off.

Open **Cache Panel** to see what your portal has cached. You can look up a key, read its value, change or delete it, and flush the cache.

Open **Celery Panel** to see the background workers, the tasks and the queues. When it lists no worker, nothing takes tasks from the queue, and syncs and backups wait until a worker starts.

:::{admonition} Flushing the cache clears its whole Redis database
:class: warning

When you flush the cache, you clear the whole Redis database the cache uses. The task queue and the task results are kept in other databases of the same Redis, so tasks waiting in the queue survive. If whoever deploys your portal points the queue at the cache's database with [`CELERY_BROKER_URL`](../../portal-developers/reference/settings.md#celery_broker_url), every waiting task is lost with the flush.
:::

## Pause a scheduled task

The tasks that run on a timetable, such as the weekly refresh of profiles from ORCID and ROR and your portal's backups, are under **Periodic Tasks**, then **Periodic tasks**. As a superuser, you see each task's **Enabled** column, its schedule and its **Last Run Datetime**. To pause one, tick it and choose **Disable selected tasks** from the actions. Don't delete it. FairDM creates a task it ships again, with its default schedule, the next time the database is brought up to date.

The schedule runs only while your portal's scheduler runs beside the worker. If **Last Run Datetime** stays empty or stops moving, ask whoever deploys your portal to check it. The same person sets up the backups and their schedule, as [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md) describes. The profile refresh runs once [every week](orcid-and-ror.md#the-weekly-refresh), on Mondays.
