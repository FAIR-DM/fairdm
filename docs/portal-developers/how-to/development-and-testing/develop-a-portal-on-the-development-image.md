# Develop a portal on the development image

The development image runs your portal on your own machine with no Dockerfile of your own. You mount your code from the checkout and keep your dependencies in a volume, so an edit to a Python file reloads the server. A portal generated from the [portal template](../settings-and-deployment/create-a-portal-from-the-portal-template.md) has this compose file already, as `compose.yaml`, with the image version and PostGIS tag filled in.

## Before you start

You need Docker with Compose 2.24 or later, and a portal repository with a `pyproject.toml` and a `uv.lock`. Your portal's `config` package sets up Django, so the settings module is `config.settings`, and it exposes the Celery application as [How to run a background worker in a container](../settings-and-deployment/run-a-background-worker-in-a-container.md) shows.

## Steps

1. Find the image version and the PostGIS tag your FairDM declares in the `[tool.fairdm.platform]` table. [Container images](../../../framework/reference/settings-and-deployment/container-images.md#toolfairdmplatform) describes where to read it.

2. Save this as `compose.yaml` in your portal's repository. Write the image version in place of `1.0.0` and the PostGIS tag in place of `17-3.5` if yours differ. It is the portal template's development stack.

   ```{literalinclude} ../../../../template/compose.yaml
   :language: yaml
   ```

3. Start the stack.

   ```bash
   docker compose up
   ```

4. If you work on Linux and your user id is not 1000, add `user: "<your id>:<your group id>"` to the `django` service. The containers run as user id 1000, and the user needs to write to your checkout.

## The result

The first start installs your locked dependencies into the `venv` volume. The portal then answers on <http://localhost:8000>. An edit to a Python file reloads the server.

The development image sets `DJANGO_ENV=development`, so the portal runs with FairDM's development settings. Those settings show Django's debug pages, so the compose file publishes the port on your own machine only. Redis is set, so the portal uses a real cache and the worker runs tasks in the background. Email is printed to the console. [Settings](../../../framework/reference/settings-and-deployment/settings.md) gives each setting's development value.

The worker and Celery beat, the scheduler, wait for the web container to be healthy, so they never install into the volume at once. Uploaded files are written to `media/` in your checkout, and backups to the `backups` volume. The stack reads `.env` beside it when there is one, so a secret key or any other setting you put there reaches the containers. To change the settings the portal runs with, see [How to override a FairDM setting](../settings-and-deployment/override-a-fairdm-setting.md). What the image contains is in [Container images](../../../framework/reference/settings-and-deployment/container-images.md).
