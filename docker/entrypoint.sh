#!/bin/sh
# Start sequence of the FairDM base images.
#
#   web (default)  migrate, run the start checks (fairdm_start_checks), collect static
#                  files, run the start steps, then serve with gunicorn
#   worker [args]  run a Celery worker; extra arguments go to Celery
#   beat [args]    run Celery beat, the scheduler; extra arguments go to Celery. Run one per portal
#   anything else  run as given
#
# Start steps are the executable files in FAIRDM_START_DIR (default /docker-entrypoint.d), run in
# name order after collectstatic. A file that is not executable is skipped with a line on stderr.
# Any failing step stops the start with its exit status.
set -eu

start_dir="${FAIRDM_START_DIR:-/docker-entrypoint.d}"

case "${1:-web}" in
  web)
    # Takes a database lock, so web containers that start together migrate one at a time.
    python manage.py migrate_locked
    # Reads the database and runs gpg, so it runs once here and not in every process (ADR 0058).
    python manage.py fairdm_start_checks
    python manage.py collectstatic --noinput
    for step in "$start_dir"/*; do
      [ -f "$step" ] || continue
      if [ -x "$step" ]; then
        "$step"
      else
        echo "skipping $step: not executable" >&2
      fi
    done
    exec gunicorn "${WSGI_APP:-config.wsgi:application}"
    ;;
  worker)
    shift
    exec celery --app "${CELERY_APP:-fairdm.conf.celery}" worker "$@"
    ;;
  beat)
    shift
    exec celery --app "${CELERY_APP:-fairdm.conf.celery}" beat "$@"
    ;;
  *)
    exec "$@"
    ;;
esac
