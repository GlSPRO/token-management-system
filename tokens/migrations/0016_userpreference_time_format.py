from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("tokens", "0015_sqlite_audit_table"),
    ]

    operations = [
        migrations.AddField(
            model_name="userpreference",
            name="time_format",
            field=models.CharField(
                choices=[("24h", "24-hour (23:59)"), ("12h", "12-hour (11:59 PM)")],
                default="24h",
                max_length=10,
            ),
        ),
    ]
