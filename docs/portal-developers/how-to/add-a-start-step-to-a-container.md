# Add a start step to a container

A start step is a piece of setup the portal's container does on every start, before it serves the portal.

This guide adds a start step that loads the sediment portal's vocabularies. It builds on the [fields guide](../guides/fields.md#loading-the-vocabulary), which gives the texture field its terms from a vocabulary file in the repository, so loading the file on every start means a new release of it reaches the portal with the next deploy. A start step is a script that the container runs after it migrates the database and collects the static files, one at a time in the [start sequence](../reference/container-images.md#start-sequence).

## Write the step

1. Write the step as an executable file, a shell script or a Python script with a `#!/usr/bin/env python` first line:

   ```{literalinclude} ../example/docker-entrypoint.d/10-sync-vocabularies
   :language: sh
   :caption: docker-entrypoint.d/10-sync-vocabularies
   ```

   Steps run in the order of their file names, so a number at the front of each name sets the order.

2. Copy the folder into the image. Add the last of these lines to the portal's Dockerfile, after the `COPY` that puts the code in `/app`:

   ```{literalinclude} ../example/Dockerfile
   :language: dockerfile
   :caption: Dockerfile
   :start-at: COPY --chown=fairdm:fairdm . /app
   :emphasize-lines: 2
   ```

   `--chmod=755` makes each file executable.

3. Commit and push. Once the workflow has published the new image, pull it on the server and recreate the containers:

   ```bash
   docker compose pull
   docker compose up --detach
   ```

The step runs as the user `fairdm`, in `/app`, with the container's environment, and the database is migrated by then, so `python manage.py` works. `sync_vocabularies` loads the same file the same way each time it runs. Write every step to be safe to run again like this, because it runs on every start.

:::{admonition} A failing step stops the portal
:class: warning

A step that exits with a non-zero status stops the start, and the container exits with that status, as it does when `migrate` fails. A file that isn't executable is skipped, with `skipping /docker-entrypoint.d/10-sync-vocabularies: not executable` in the log.
:::

## Try a step without rebuilding

To try a step before it is in the image, mount the folder into a one-off container of the stack, which runs the start sequence and then serves the portal until you stop it:

```bash
docker compose run --rm --volume "$PWD/docker-entrypoint.d:/docker-entrypoint.d:ro" django
```

The container runs as user id 1000, which must be able to read the folder and its files, or the folder counts as empty and no step runs. `FAIRDM_START_DIR` names another folder to read the steps from. The `worker`, `beat` and any other command run no start steps. The container runs every regular file in the [start folder](../reference/container-images.md#start-steps) in the order of the file names, and skips a file that isn't executable.

## The result

Every start of the container runs `10-sync-vocabularies` after the migration, and the log shows it before gunicorn starts. The texture field's terms match the vocabulary file in the image, and the portal keeps serving when the step has nothing new to load. A step that fails stops the start, so the failure shows in `docker compose logs django`.
