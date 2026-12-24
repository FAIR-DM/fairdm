# Add a start step to a container

A start step is a script the portal's container runs every time it starts, after it migrates the database and collects the static files, and before it serves the portal. This page adds one that loads the portal's vocabularies.

The [container images reference](../reference/container-images.md#start-sequence) lists what the portal's container does on start. The sediment portal's texture field takes its terms from a vocabulary file in the repository, as the [fields guide](../guides/fields.md#loading-the-vocabulary) sets up, so loading it on every start means a new release of the file reaches the portal with the next deploy.

## Write the step

1. Write the step as an executable file, a shell script or a Python script with a `#!/usr/bin/env python` first line:

   ```{literalinclude} ../example/docker-entrypoint.d/10-sync-vocabularies
   :language: sh
   :caption: docker-entrypoint.d/10-sync-vocabularies
   ```

   Steps run in the order of their file names, so a number at the front of each name sets the order.

2. Copy the folder into the image. Add this line to the portal's Dockerfile, after the `COPY` that puts the code in `/app`:

   ```dockerfile
   COPY --chmod=755 docker-entrypoint.d/ /docker-entrypoint.d/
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

The container runs as user id 1000, which must be able to read the folder and its files, or the folder counts as empty and no step runs. `FAIRDM_START_DIR` names another folder to read the steps from. The `worker`, `beat` and any other command run no start steps. The [container images reference](../reference/container-images.md#start-steps) lists every rule.
