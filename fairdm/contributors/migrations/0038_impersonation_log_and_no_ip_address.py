from django.db import migrations, models

from fairdm.core.vocabularies import ROR


def store_ror_ids_bare(apps, schema_editor):
    """Rewrite a stored ROR address as the bare ID, unless that ID is already held."""
    Identifier = apps.get_model("contributors", "ContributorIdentifier")
    prefix = "https://ror.org/"
    for row in Identifier.objects.filter(type_id=ROR, value__startswith=prefix):
        bare = row.value.removeprefix(prefix).strip()
        if not Identifier.objects.filter(type_id=ROR, value=bare).exists():
            row.value = bare
            row.save(update_fields=["value"])


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0037_scheduled_tasks_follow_the_moved_app"),
    ]

    operations = [
        migrations.RunPython(store_ror_ids_bare, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="claimingauditlog",
            name="ip_address",
        ),
        migrations.AlterField(
            model_name="claimingauditlog",
            name="method",
            field=models.CharField(
                choices=[
                    ("orcid", "ORCID Social Login"),
                    ("email", "Email Verification"),
                    ("token", "Claim Token Link"),
                    ("admin_merge", "Admin-Initiated Merge"),
                    ("admin_manual", "Admin Manual Activation"),
                    ("impersonation", "Impersonation"),
                ],
                help_text="How the claim was made.",
                max_length=20,
                verbose_name="method",
            ),
        ),
    ]
