import re

from django.db import migrations, models

from fairdm.core.vocabularies import ROR


ADDRESS = re.compile(r"^(?:https?://)?(?:www\.)?ror\.org/", re.IGNORECASE)


def store_ror_ids_bare(apps, schema_editor):
    """Rewrite a stored ROR address as the bare ID.

    An address whose bare ID the same contributor already holds is deleted as a
    repeat. One whose bare ID another contributor holds is left, as two contributors
    claiming one ID is for a person to settle.
    """
    Identifier = apps.get_model("contributors", "ContributorIdentifier")
    for row in Identifier.objects.filter(type_id=ROR, value__iregex=ADDRESS.pattern):
        bare = ADDRESS.sub("", row.value.strip())
        held = Identifier.objects.filter(type_id=ROR, value=bare).first()
        if held is None:
            row.value = bare
            row.save(update_fields=["value"])
        elif held.related_id == row.related_id:
            row.delete()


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
