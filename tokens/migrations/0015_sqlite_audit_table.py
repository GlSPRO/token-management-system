from django.db import migrations


def create_audit_table_for_non_postgres(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        return
    schema_editor.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT,
          action TEXT,
          table_name TEXT,
          row_id TEXT,
          changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          before_data TEXT,
          after_data TEXT
        );
        """
    )


def drop_audit_table_for_non_postgres(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        return
    schema_editor.execute("DROP TABLE IF EXISTS audit_log;")


class Migration(migrations.Migration):
    dependencies = [
        ("tokens", "0014_label_token_display_name"),
    ]

    operations = [
        migrations.RunPython(
            create_audit_table_for_non_postgres,
            drop_audit_table_for_non_postgres,
        ),
    ]
