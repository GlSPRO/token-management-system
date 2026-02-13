from pathlib import Path
from django.db import migrations


def _read_sql():
    sql_path = Path(__file__).resolve().parents[2] / 'sql' / 'business_operations.sql'
    return sql_path.read_text(encoding='utf-8')


def apply_sql(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    sql = _read_sql()
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(sql)


def unapply_sql(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    reverse_sql = """
    DROP VIEW IF EXISTS investor_dividend_view;
    DROP VIEW IF EXISTS token_performance_view;
    DROP FUNCTION IF EXISTS sp_run_dividend_schedule(bigint);
    DROP FUNCTION IF EXISTS sp_label_sell_tokens(bigint, bigint, bigint, numeric, numeric);
    DROP FUNCTION IF EXISTS sp_issue_tokens(bigint, bigint, bigint, numeric, numeric);
    """
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(reverse_sql)


class Migration(migrations.Migration):

    dependencies = [
        ('tokens', '0003_dividendschedule_userpreference_analyticssnapshot_and_more'),
    ]

    operations = [
        migrations.RunPython(apply_sql, unapply_sql),
    ]
