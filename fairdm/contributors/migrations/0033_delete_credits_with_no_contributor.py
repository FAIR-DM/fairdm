from django.db import migrations


def delete_credits_with_no_contributor(apps, schema_editor):
    """Delete the credits that name nobody, so the contributor can be required."""
    Contribution = apps.get_model("contributors", "Contribution")
    Contribution.objects.using(schema_editor.connection.alias).filter(
        contributor__isnull=True
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0032_withheldprofile"),
    ]

    operations = [
        migrations.RunPython(
            delete_credits_with_no_contributor, migrations.RunPython.noop
        ),
    ]
