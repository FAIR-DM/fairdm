### Fixed

- A production portal now stops with an error naming the addon when an addon cannot be imported, defines no `__fdm_setup_module__`, or has a setup module that cannot be found. Before, it logged a line and started without the addon. A portal run with `DJANGO_ENV=development` still logs a warning and skips it.
- `manage.py show_config SETTING` names `portal settings module` for a setting your settings module assigned or changed after `fairdm.setup()`, instead of naming the layer before it.
- `fairdm.setup()` no longer replaces the `__file__` of your settings module.
- `manage.py cleanup_permissions` no longer deletes the permissions of proxy models or the ones django-adminactions creates. It takes a new `--dry-run` option that lists the stale permissions and deletes nothing. A dry run can still create a content type the database lacks.
- Several web containers that start at once no longer run the same migrations at the same time. The image's web start runs the new `manage.py migrate_locked`, which takes a PostgreSQL advisory lock around `migrate`.
- The wheel no longer contains the `demo` project.
- Clearing the cache no longer empties the Celery task queue. The cache keeps the database in `REDIS_URL`, the broker uses database `1` and the results database `2`. Set `CELERY_BROKER_URL` or `CELERY_RESULT_BACKEND` to use other addresses.

### Changed

- `manage.py` no longer sets `DJANGO_ENV=development` for you, so an unset `DJANGO_ENV` means production there as everywhere else. The development compose stack sets it, and outside Docker you run `export DJANGO_ENV=development` first.
- The checks for missing portal roles (`fairdm.E500`), development accounts (`fairdm.E501`) and an unusable backup key (`fairdm.E701`) read the database or run `gpg`. They run once when the image's `web` service starts, after `migrate`, with the new `manage.py fairdm_start_checks`, and no longer in every process the portal starts. Like the start-up guard, it ignores `SILENCED_SYSTEM_CHECKS`, so these checks cannot be silenced. A portal that does not use FairDM's image, or a container started with another command, runs that command before it starts serving.
- The container image's user owns only the static files, the uploaded media and the backups. The code, the Python environment and the start steps belong to root. The images run under `tini`, install `libgdal36` in place of `gdal-bin`, and carry a health check for the `web` command. A container that runs the worker or beat disables it.
- `docker-compose.yml` publishes PostgreSQL and Redis on `127.0.0.1` only.
- `FAIRDM_INVITATION_ONLY_SIGNUP` can be set as an environment variable.

### Removed

- The environment variables `DJANGO_CACHE`, `DJANGO_READ_DOT_ENV_FILE`, `DJANGO_SECURE`, `FAIRDM_ALLOW_PUBLIC_REGISTRATION`, `USE_DOCKER` and `DJANGO_SUPERUSER_PASSWORD`, which FairDM did not read. Django's own `createsuperuser` still reads `DJANGO_SUPERUSER_PASSWORD`.

### Security

- A production portal stops with the new check `fairdm.E802` when a control-room settings dictionary it assigns leaves out `REQUIRE_SUPERUSER: True` and names no `ALLOWED_GROUPS`. The control-room package's own default lets every staff account in, and assigning a whole dictionary dropped FairDM's rule without any message.
