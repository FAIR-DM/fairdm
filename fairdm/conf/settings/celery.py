"""Celery settings: the Redis broker and result backend, on databases of their own.

The broker and the result backend are ``REDIS_URL`` with its database replaced by 1 and 2, so
flushing the cache, which uses the URL's own database, never empties the queue.
``CELERY_BROKER_URL`` and ``CELERY_RESULT_BACKEND`` replace them when set.

Owns the background-task settings. A portal supplies task-specific time limits and the beat
schedule. It may also run no worker at all.
"""

from fairdm.conf.redis_urls import with_database

env = globals()["env"]

CELERY_TIMEZONE = env("DJANGO_TIME_ZONE")

CELERY_RESULT_EXTENDED = True

# https://github.com/celery/celery/pull/6122
CELERY_RESULT_BACKEND_ALWAYS_RETRY = True

CELERY_RESULT_BACKEND_MAX_RETRIES = 10

CELERY_ACCEPT_CONTENT = ["json"]

CELERY_TASK_SERIALIZER = "json"

CELERY_RESULT_SERIALIZER = "json"

CELERY_TASK_TIME_LIMIT = 5 * 60

CELERY_TASK_SOFT_TIME_LIMIT = 60

CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

CELERY_WORKER_SEND_TASK_EVENTS = True

CELERY_TASK_SEND_SENT_EVENT = True

CELERY_TASK_EAGER_PROPAGATES = True

# `or`, because a variable set to "" bypasses the schema default in `env()`.
CELERY_BROKER_URL = env("CELERY_BROKER_URL") or with_database(env("REDIS_URL"), 1)

CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND") or with_database(
    env("REDIS_URL"), 2
)

CELERY_TASK_ALWAYS_EAGER = False
