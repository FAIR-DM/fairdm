# Configuration checks

You can find out what is wrong with your portal's configuration before a visitor does, with one command. A portal in production refuses to start while the worst problems remain, and the same checks tell you which.

Your portal's configuration comes from its settings and from environment variables that whoever deploys it sets: the secret key, the database, the allowed hosts, the mail server and more. You rarely see a mistake there on the home page. You see it later, as a sign-up that never sends its email, a backup written to the server it was meant to protect, or a secret key anyone could look up. FairDM adds its checks to Django's own check framework, so one command reports them all, and you can look up each problem's id on the [Configuration checks](../reference/configuration-checks.md) reference page. This guide covers how you run them, the guard that stops a production portal, and how you silence one you have decided to accept.

## Running the checks

Run the checks in your portal's `django` container, which has the same environment as the running portal:

```bash
docker compose exec django python manage.py check --deploy
```

A check reads the settings in force, so if you run it in a shell with different environment variables, it reports on a different portal. `--deploy` adds the checks meant for a live portal, and it judges against production standards whatever `DJANGO_ENV` says. Without it, the command leaves those checks out.

When every check passes, you see "System check identified no issues" and the number of messages it silenced. FairDM silences one of its own accord, `guardian.W001`, which cannot see how FairDM sets up its permission checks. Otherwise you see each problem listed under **ERRORS** or **WARNINGS**, with its id, a message and a hint, such as:

```text
?: (fairdm.E200) Cache backend 'django_redis.cache.RedisCache' is not a shared cache suitable for production.
	HINT: Set REDIS_URL to a Redis instance. Example: redis://localhost:6379/1
```

Look the id up on the reference page for what it means and how to fix it. You also see checks from Django and the other packages your portal installs, such as Django's `security.W004`, beside FairDM's, and you look their ids up in those packages' own documentation.

### Running some of them

Every check carries tags, such as `database`, `security` or `email`, and with `--tag` you run only the checks that carry one. Pass `--deploy` as well, because a tag does not bring in the deployment checks by itself:

```bash
docker compose exec django python manage.py check --deploy --tag database --tag caches
```

With the `production_critical` tag you run only the checks that can stop a production portal from starting:

```bash
docker compose exec django python manage.py check --deploy --tag production_critical
```

The checks that read the database or run `gpg` carry the `web_start` tag instead, and your portal runs them once each time its `web` service starts. To see what that start would decide, run the same command the image runs, which ignores the silenced list:

```bash
docker compose exec django python manage.py fairdm_start_checks
```

### In a deployment pipeline

The command exits with a non-zero status when it finds an error, so if you run it in a pipeline step with the production environment, the step fails before a broken configuration goes live. To fail on warnings too, add `--fail-level WARNING`:

```bash
docker compose run --rm django python manage.py check --deploy --fail-level WARNING
```

## The start-up guard

Your portal, on the production settings, runs the production-critical checks every time it starts, and refuses to start when one fails. You see every failure at once, under one heading:

```text
SystemCheckError: FairDM production configuration is invalid:

?: (fairdm.E001) SECRET_KEY carries an insecure, published value.
	HINT: Set DJANGO_SECRET_KEY to a private, randomly generated value of 50+ characters.
```

Every management command you run stops the same way while a fault remains, `check --deploy` included. Fix those faults first, and then run the checks again to see the ones the guard does not cover. [Fix a portal that will not start](../how-to/fix-a-portal-that-will-not-start.md) goes through the common ones.

The guard covers what would make your live portal unsafe or unusable: the secret key, the allowed hosts, debug mode, the database, the cache, email, the backup key and storage, the count of proxies in front of the portal, and the control-room panels. The portal roles, the development accounts and whether the backup key can be used are checked once each time the `web` service starts instead, because they read the database or run `gpg`. A failing one stops that start. The guard leaves out the checks of the background worker's queue, because a portal can serve pages without one.

:::{admonition} Only "development" turns the guard off
:class: note

The guard stands down only when `DJANGO_ENV` is exactly `development`. An unset variable means `production`, and `staging`, `Production` or an empty value are all checked as production. A forgotten or mistyped variable therefore gives the strictest settings, never the loosest.
:::

One check stops a portal in every environment. `fairdm.E400` finds a language list that disagrees with itself, and it runs while the settings load, before any command can.

## Silencing a check

You can take a warning you have decided to accept out of the report, so that it stops hiding the problems you have not. If your portal deliberately keeps its backups on a volume that is itself backed up, for example, you accept `fairdm.W700`. Silencing is a setting, so whoever deploys your portal adds the id to `SILENCED_SYSTEM_CHECKS` in its settings module, after the `fairdm.setup()` call:

```python
SILENCED_SYSTEM_CHECKS += ["fairdm.W700"]
```

The list is added to, not replaced, because FairDM already puts an entry in it. After a restart, you no longer see the id in the report, and it is counted only in the "silenced" total on its last line.

Silencing does not switch a check off where it matters most. The start-up guard ignores the silenced list, so a production-critical check still stops your portal. The `web` start does the same for `fairdm.E500`, `fairdm.E501` and `fairdm.E701`, and `fairdm.E400` cannot be silenced at all. Silence a check only when you know what it protects: a silenced `fairdm.E006` leaves every sign-in failing, and a silenced `fairdm.W700` hides that the backups would be lost with the server.
