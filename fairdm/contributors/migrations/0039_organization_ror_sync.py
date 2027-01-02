from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("contributors", "0038_impersonation_log_and_no_ip_address"),
    ]

    operations = [
        migrations.AddField(
            model_name="organization",
            name="ror_sync",
            field=models.BooleanField(
                db_default=True,
                default=True,
                help_text="Whether the weekly refresh keeps the city, country and map point in step with ROR. Saving a changed place on the editing page turns it off.",
                verbose_name="follows ROR",
            ),
        ),
    ]
