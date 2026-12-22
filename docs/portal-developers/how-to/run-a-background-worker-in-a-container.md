# Run a background worker in a container

Work that takes longer than a page should wait for runs as a Celery task on a worker, a container of the portal's own image. This page writes a task of the portal's own and runs it on the worker.

The [deployment guide](../guides/deployment.md#the-worker-and-the-scheduler) starts the worker, with the scheduler, beside the web container, and explains how it finds the Celery app in the portal's `config` package. FairDM's own tasks, such as the backups, run on the same worker.

## Write a task

A task is a function in a module named `tasks.py` in the app, decorated with Celery's `shared_task`:

```{literalinclude} ../example/sediments/tasks.py
:language: python
:caption: sediments/tasks.py
:pyobject: count_undated_samples
```

The Celery app finds a `tasks.py` in every installed app when it starts, so there is nothing to register. Call the task with `delay()` from a view, a signal or a management command, and the call returns at once while a worker runs it:

```python
from sediments.tasks import count_undated_samples

count_undated_samples.delay()
```

Pass a task the identifiers of records rather than the records themselves, since its arguments travel through Redis as JSON.

## Run it on the worker

1. Rebuild the image, so the worker has the new module, and restart the worker:

   ```bash
   docker build --build-arg FAIRDM_IMAGE_VERSION=1.0.0 -t sediment-portal .
   docker compose up -d worker
   ```

2. Follow the worker's log, and call the task from a shell in the web container:

   ```bash
   docker compose logs -f worker
   docker compose exec web python manage.py shell -c "from sediments.tasks import count_undated_samples; count_undated_samples.delay()"
   ```

   The log shows the task received and succeeded, with the count it returned.

Everything after `worker` in the service's command goes to Celery, as in `worker --loglevel INFO --concurrency 2`. If the Celery app isn't in the `config` package, set `CELERY_APP` to the module that holds it.

:::{admonition} The worker needs the web container's settings
:class: note

The worker reads the same settings as the web container, so it takes the same environment file. It runs none of the start sequence, and never migrates the database, so start it once the web container has. Without a worker, tasks wait in Redis and nothing runs them.
:::

A development portal with no `REDIS_URL` runs every task straight away, in the process that calls it, so tasks work without a worker while you develop. The settings that shape the worker, such as its time limits, are in the [background tasks settings](../reference/settings.md#background-tasks).
