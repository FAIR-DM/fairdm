# Configuration checks

You can find out what is wrong with your portal's configuration before a visitor does, with one command. In production, your portal also refuses to start while the worst problems remain.

A mistake in the secret key, the database, the allowed hosts or the mail server rarely shows on the home page. You find it later, as a sign-up that never sends its email, a backup written to the server it was meant to protect, or a secret key anyone could look up. FairDM adds its checks to Django's own, so one command reports them all. You run it on the server, and whoever deploys your portal changes the settings it points at. Every id it prints is in the [list of FairDM's configuration checks](../reference/configuration-checks.md), with what it means and how it is fixed.

## Run the checks

Run the command in your portal's `django` container, which has the same environment as the running portal:

```bash
docker compose exec django python manage.py check --deploy
```

The command reads the settings in force, so in a shell with different environment variables it reports on a different portal. `--deploy` adds the checks for a live portal. Without it, you miss them. It judges against production standards whatever `DJANGO_ENV` says, except for `fairdm.E501` and `fairdm.W700`, which stand down when `DJANGO_ENV` is `development`.

Each problem is listed under **ERRORS** or **WARNINGS** with its id, a message and a hint:

```text
?: (fairdm.E001) SECRET_KEY carries an insecure, published value.
	HINT: Set DJANGO_SECRET_KEY to a private, randomly generated value of 50+ characters.
```

A portal with nothing wrong still prints `fairdm.I400`, which lists the pages attached to each kind of record, and ends with a line such as "System check identified 1 issue (1 silenced).". The silenced one is `guardian.W001`, which FairDM silences for you. You also see checks from Django and the packages your portal installs, such as `security.W004`. Look those ids up in their own documentation.

## Run only some

Every check carries tags, such as `database`, `security` or `email`. With `--tag` you run only the checks that carry one. Add `--deploy` as well, because a tag does not bring in the deployment checks by itself:

```bash
docker compose exec django python manage.py check --deploy --tag database --tag caches
```

With `production_critical`, you run only the checks that can stop a production portal from starting:

```bash
docker compose exec django python manage.py check --deploy --tag production_critical
```

The checks that read the database or run `gpg` carry `web_start` instead, and they run once each time your `web` service starts. To see what that start would decide, run the command the image runs. It ignores the silenced list:

```bash
docker compose exec django python manage.py fairdm_start_checks
```

In a deployment pipeline, `check --deploy` exits with a non-zero status when it finds an error, so the step fails before a broken configuration goes live. Add `--fail-level WARNING` to fail on warnings too:

```bash
docker compose run --rm django python manage.py check --deploy --fail-level WARNING
```

## What stops your portal

On the production settings, your portal runs the production-critical checks every time it starts and refuses to start when one fails. This start-up guard shows you every failure at once, under one heading:

```text
SystemCheckError: FairDM production configuration is invalid:

?: (fairdm.E001) SECRET_KEY carries an insecure, published value.
	HINT: Set DJANGO_SECRET_KEY to a private, randomly generated value of 50+ characters.
```

Every management command stops the same way while a fault remains, `check --deploy` included. Fix those faults first, then run the checks again to see the ones the guard does not cover. Most are one environment variable that whoever deploys your portal has to set, and each has [a short fix](../how-to/fix-a-portal-that-will-not-start.md).

The guard covers what would make your live portal unsafe or unusable: the secret key, the allowed hosts, debug mode, the database, the cache, email, email verification at sign-up, the backup key and storage, the count of proxies in front of the portal, and the control-room panels. It leaves out the checks of the background worker's queue, because a portal can serve pages without one. The portal roles, the development accounts and whether the backup key works are checked once each time the `web` service starts instead, because they read the database or run `gpg`.

:::{admonition} Only "development" turns the guard off
:class: note

You turn the guard off only with a `DJANGO_ENV` of exactly `development`, which whoever deploys your portal sets in [`DJANGO_ENV`](../../portal-developers/reference/settings.md#django_env). An unset variable means `production`, and `staging`, `Production` or an empty value are all checked as production. A forgotten or mistyped variable therefore gives you the strictest settings, never the loosest.
:::

One check stops a portal in every environment. `fairdm.E400` finds a language list that disagrees with itself, and it runs while the settings load, before any command can.

## Silence a check

You can take a warning you have decided to accept out of the report, so that it stops hiding the problems you have not. If your portal deliberately keeps its backups on a volume that is itself backed up, for example, you accept `fairdm.W700`. Whoever deploys your portal adds the id to [`SILENCED_SYSTEM_CHECKS`](../../portal-developers/reference/settings.md#silenced_system_checks) in the portal's settings module, after the `fairdm.setup()` call:

```python
SILENCED_SYSTEM_CHECKS += ["fairdm.W700"]
```

The list is added to, not replaced, because FairDM already puts an entry in it. After a restart you no longer see the id in the report, and it counts only in the "silenced" total on the last line.

Silencing does not switch a check off where it matters most. The start-up guard ignores the silenced list, so a production-critical check still stops your portal. The `web` start does the same for `fairdm.E500`, `fairdm.E501` and `fairdm.E701`, and you can't silence `fairdm.E400` at all. Silence a check only when you know what it protects. A silenced `fairdm.E006` hides why every sign-in fails, and a silenced `fairdm.W700` hides that the backups would be lost with the server.
