# ADR 0056 — The database and gpg checks run once, at web start

**Status:** accepted

## Decision

Three production checks read the database or run `gpg`: the portal roles are present
(`fairdm.E500`), no development account exists (`fairdm.E501`) and the backup key can encrypt
(`fairdm.E701`). They carry the `web_start` tag and no longer carry `production_critical`, so
`FairDMConfig.ready()` leaves them out of the checks it runs when a process starts on the
production baseline. They stay deployment checks, so `manage.py check --deploy` runs them.

The web start of FairDM's image runs them once, after `migrate` and before `collectstatic`:

```bash
python manage.py fairdm_start_checks
```

The command runs the `web_start` checks through the same function as the guard in `ready()`.
Neither reads `SILENCED_SYSTEM_CHECKS`, so these three checks cannot be silenced, as before they
moved. A failing check stops the start with the check's message. `manage.py check --deploy --tag
web_start` stays available to run them on demand, and it does honour a silenced id.

Only the image's `web` command runs the start checks. A container started with another command, such
as `gunicorn` or `uvicorn` given directly, or a hosting platform that bypasses the entrypoint, runs
none of the start sequence. It must run `python manage.py fairdm_start_checks` itself, after
`migrate`, before it serves. A portal that does not use the image does the same.

The configuration-only checks stay in `production_critical` and keep running in every process, as
[ADR 0002](0002-configuration-checks-run-in-production-only.md) decided.

## Why

`ready()` runs in every process the portal starts: each web worker, each Celery worker and beat,
and every management command. Three of the checks it ran there opened a database connection or
started `gpg`. A web server with several workers did that once per worker, and a worker that never
serves a request did it as well. Their answer does not change from one process to the next, so one
run per start is enough.

Their place in the start is fixed by what they read. The portal roles exist only once `migrate` has
run, so the check cannot come earlier. Static files do not depend on the answer, but there is no
reason to spend a build step on a start that is about to be refused.

## Revisit if

A deployment starts the portal without the image's start sequence and cannot run a command before
it serves. It would need the checks back in `ready()` for that deployment only.
