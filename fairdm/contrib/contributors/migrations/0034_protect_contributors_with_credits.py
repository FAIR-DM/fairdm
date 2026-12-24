import auto_prefetch
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0033_delete_credits_with_no_contributor"),
    ]

    operations = [
        migrations.AlterField(
            model_name="contribution",
            name="contributor",
            field=auto_prefetch.ForeignKey(
                help_text="The person or organisation that contributed to the project or dataset.",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="contributions",
                to="contributors.contributor",
                verbose_name="contributor",
            ),
        ),
        migrations.AlterField(
            model_name="contributor",
            name="config",
            field=models.JSONField(
                blank=True,
                default=dict,
                help_text="Extra settings for this contributor, stored as JSON. Leave it empty unless a site extension tells you what to put here.",
                verbose_name="configuration",
            ),
        ),
        migrations.AlterField(
            model_name="person",
            name="is_claimed",
            field=models.BooleanField(
                db_index=True,
                default=False,
                help_text="Whether this person has taken over their profile by signing in. It is off for a profile that was created for them, or that they were invited to claim.",
                verbose_name="is claimed",
            ),
        ),
    ]
