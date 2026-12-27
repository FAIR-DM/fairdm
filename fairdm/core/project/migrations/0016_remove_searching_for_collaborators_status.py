from django.db import migrations, models

SEARCHING_FOR_COLLABORATORS = 4
IN_PROGRESS = 2


def move_to_in_progress(apps, schema_editor):
    Project = apps.get_model("project", "Project")
    Project.objects.filter(status=SEARCHING_FOR_COLLABORATORS).update(
        status=IN_PROGRESS
    )


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0015_trigram_search_indexes"),
    ]

    operations = [
        migrations.RunPython(move_to_in_progress, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="project",
            name="status",
            field=models.IntegerField(
                choices=[
                    (0, "Concept"),
                    (1, "Planning"),
                    (2, "In progress"),
                    (3, "Complete"),
                ],
                default=0,
                help_text="The current lifecycle stage of the project.",
                verbose_name="status",
            ),
        ),
    ]
