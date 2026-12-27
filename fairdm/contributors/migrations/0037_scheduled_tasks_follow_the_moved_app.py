"""Point scheduled tasks at the contributors app's new module path.

The app moved from ``fairdm.contrib.contributors`` to ``fairdm.contributors``, and a
Celery task is named by its module path, so a stored schedule would name a task that
no longer exists.
"""

from django.db import migrations
from django.utils import timezone

OLD = "fairdm.contrib.contributors.tasks."
NEW = "fairdm.contributors.tasks."


def rename(apps, alias, old, new):
    """Rewrite the task path of every stored schedule that starts with ``old``.

    A running beat scheduler reloads its schedules when the change marker moves, so
    the marker is moved whenever a schedule was rewritten.

    Args:
        apps: The historical app registry.
        alias: The database being migrated.
        old: The module prefix to replace.
        new: The prefix that replaces it.
    """
    periodic_task = apps.get_model("django_celery_beat", "PeriodicTask")
    changed = False
    for task in periodic_task.objects.using(alias).filter(task__startswith=old):
        task.task = new + task.task.removeprefix(old)
        task.save(using=alias, update_fields=["task"])
        changed = True
    if changed:
        marker = apps.get_model("django_celery_beat", "PeriodicTasks")
        marker.objects.using(alias).update_or_create(
            ident=1, defaults={"last_update": timezone.now()}
        )


def forwards(apps, schema_editor):
    """Move stored schedules to the new module path.

    Args:
        apps: The historical app registry.
        schema_editor: The editor of the database being migrated.
    """
    rename(apps, schema_editor.connection.alias, OLD, NEW)


def backwards(apps, schema_editor):
    """Move stored schedules back to the old module path.

    Args:
        apps: The historical app registry.
        schema_editor: The editor of the database being migrated.
    """
    rename(apps, schema_editor.connection.alias, NEW, OLD)


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0036_contribution_verbose_name_and_lowercase_labels"),
        ("django_celery_beat", "0018_improve_crontab_helptext"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
