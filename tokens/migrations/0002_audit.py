"""Create audit table and triggers for key tables.

This migration contains raw PostgreSQL DDL (functions/triggers) and will be
executed only when the database backend is PostgreSQL. For SQLite (local
development without Postgres) the migration is a no-op.
"""
from pathlib import Path
from django.db import migrations


def _get_sql_text():
    # locate sql file relative to project root
    sql_path = Path(__file__).resolve().parents[2] / 'sql' / 'audit_function_and_triggers.sql'
    return sql_path.read_text(encoding='utf-8')


def apply_audit(apps, schema_editor):
    # only apply on Postgres
    if schema_editor.connection.vendor != 'postgresql':
        return
    sql = _get_sql_text()
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(sql)


def unapply_audit(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    reverse_sql = """
    DO $$
    BEGIN
      IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_pricehistory') THEN
        EXECUTE 'DROP TRIGGER trg_audit_tokens_pricehistory ON tokens_pricehistory';
      END IF;
      IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_transaction') THEN
        EXECUTE 'DROP TRIGGER trg_audit_tokens_transaction ON tokens_transaction';
      END IF;
      IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_holding') THEN
        EXECUTE 'DROP TRIGGER trg_audit_tokens_holding ON tokens_holding';
      END IF;
      IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_token') THEN
        EXECUTE 'DROP TRIGGER trg_audit_tokens_token ON tokens_token';
      END IF;
      DROP FUNCTION IF EXISTS audit_if_changed();
      DROP TABLE IF EXISTS audit_log;
    END;
    $$;
    """
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(reverse_sql)


class Migration(migrations.Migration):

    dependencies = [
        ('tokens', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(apply_audit, unapply_audit),
    ]
