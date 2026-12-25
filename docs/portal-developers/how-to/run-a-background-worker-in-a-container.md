# Run a background worker in a container

Work that takes longer than a page should wait for runs as a Celery task on a worker, a container of the portal's own image.

This guide writes a task of the portal's own and runs it on the worker. It builds on the [deployment guide](../guides/deployment.md#the-worker-and-the-scheduler), which starts the worker with the scheduler beside the portal and finds the Celery app in the portal's `config` package. FairDM's own tasks, such as the backups, run on the same worker.

## Write a task

A task is a function in a module named `tasks.py` in the app, decorated with Celery's `shared_task`. The module imports the model the task counts:

```{literalinclude} ../example/sediments/tasks.py
:language: python
:caption: sediments/tasks.py
```

The Celery app finds a `tasks.py` in every installed app when it starts, so there is nothing to register. Call the task with `delay()` from a view, a signal or a management command, and the call returns at once while a worker runs it:

```python
from sediments.tasks import count_undated_samples

count_undated_samples.delay()
```

Pass a task the identifiers of records rather than the records themselves, since its arguments travel through Redis as JSON.

## Run it on the worker

1. In the development stack, restart the worker so it loads the new module, then follow its log:

   ```bash
   docker compose restart worker
   docker compose logs --follow worker
   ```

2. In another terminal, call the task from a shell in the `django` container:

   ```bash
   docker compose exec django python manage.py shell -c "from sediments.tasks import count_undated_samples; count_undated_samples.delay()"
   ```

   The log shows the task received and succeeded, with the count it returned.

3. Commit and push. Once the workflow has published the new image, `docker compose pull` and `docker compose up --detach` on the server give the production worker the task too.

In the production stack, everything after `worker` in the service's command goes to Celery, as in `worker --loglevel INFO --concurrency 2`. If the Celery app isn't in the `config` package, set `CELERY_APP` to the module that holds it.

:::{admonition} The worker needs the portal's settings
:class: note

The worker reads the same settings as `django`, so it takes the same environment file. It runs none of the start sequence and never migrates the database, which is why it waits for `django` to be healthy. Without a worker, tasks wait in Redis and nothing runs them.
:::

A development portal started without `REDIS_URL`, outside the development stack, runs every task straight away in the process that calls it, so tasks work without a worker. The settings that shape the worker, such as its time limits, are in the [background tasks settings](../reference/settings.md#background-tasks).

## The result

The worker's log shows `sediments.tasks.count_undated_samples` received and succeeded, with the number of sediment samples that have no collection date. The portal didn't wait for it, and the production worker runs the task after the next deploy.
