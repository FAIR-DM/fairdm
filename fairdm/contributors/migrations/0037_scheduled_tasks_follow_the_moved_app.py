"""Point scheduled tasks at the contributors app's new module path.

The app moved from ``fairdm.contrib.contributors`` to ``fairdm.contributors``, and a
Celery task is named by its module path, so a stored schedule would name a task that
no longer exists.
"""

from django.db import migrations

OLD = "fairdm.contrib.contributors.tasks."
NEW = "fairdm.contributors.tasks."


def rename(apps, old, new):
    """Rewrite the task path of every stored schedule that starts with ``old``.

    Args:
        apps: The historical app registry.
        old: The module prefix to replace.
        new: The prefix that replaces it.
    """
    periodic_task = apps.get_model("django_celery_beat", "PeriodicTask")
    for task in periodic_task.objects.filter(task__startswith=old):
        task.task = new + task.task.removeprefix(old)
        task.save(update_fields=["task"])


def forwards(apps, schema_editor):
    """Move stored schedules to the new module path.

    Args:
        apps: The historical app registry.
        schema_editor: Unused.
    """
    rename(apps, OLD, NEW)


def backwards(apps, schema_editor):
    """Move stored schedules back to the old module path.

    Args:
        apps: The historical app registry.
        schema_editor: Unused.
    """
    rename(apps, NEW, OLD)


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0036_contribution_verbose_name_and_lowercase_labels"),
        ("django_celery_beat", "0019_alter_periodictasks_options"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
