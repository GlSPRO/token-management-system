import json
from typing import Any

from django.db import connection
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver
from django.forms.models import model_to_dict
from django.core.serializers.json import DjangoJSONEncoder

from .audit_context import get_current_username
from .models import PriceHistory, Holding, Token, Transaction


_TABLE_EXISTS_CACHE: dict[str, bool] = {}


def _table_exists(table_name: str = "audit_log") -> bool:
    if table_name in _TABLE_EXISTS_CACHE:
        return _TABLE_EXISTS_CACHE[table_name]
    with connection.cursor() as cursor:
        tables = connection.introspection.table_names(cursor)
    exists = table_name in tables
    _TABLE_EXISTS_CACHE[table_name] = exists
    return exists


def _serialize_instance(instance: Any) -> dict[str, Any]:
    data = model_to_dict(instance)
    data["id"] = instance.pk
    return data


def _write_audit(action: str, table_name: str, row_id: Any, before_data: Any, after_data: Any) -> None:
    if connection.vendor == "postgresql":
        # PostgreSQL audit is written by DB triggers.
        return
    if not _table_exists("audit_log"):
        return

    username = get_current_username()
    before_payload = json.dumps(before_data, ensure_ascii=False, cls=DjangoJSONEncoder) if before_data is not None else None
    after_payload = json.dumps(after_data, ensure_ascii=False, cls=DjangoJSONEncoder) if after_data is not None else None
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO audit_log (username, action, table_name, row_id, before_data, after_data)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            [username, action, table_name, str(row_id) if row_id is not None else "", before_payload, after_payload],
        )


@receiver(pre_save, sender=Token)
@receiver(pre_save, sender=Holding)
@receiver(pre_save, sender=Transaction)
@receiver(pre_save, sender=PriceHistory)
def capture_before_state(sender, instance, **kwargs):
    if not instance.pk:
        instance._audit_before = None
        return
    try:
        prev = sender.objects.get(pk=instance.pk)
        instance._audit_before = _serialize_instance(prev)
    except sender.DoesNotExist:
        instance._audit_before = None


@receiver(post_save, sender=Token)
@receiver(post_save, sender=Holding)
@receiver(post_save, sender=Transaction)
@receiver(post_save, sender=PriceHistory)
def audit_save(sender, instance, created, **kwargs):
    action = "INSERT" if created else "UPDATE"
    before_data = None if created else getattr(instance, "_audit_before", None)
    after_data = _serialize_instance(instance)
    _write_audit(action, instance._meta.db_table, instance.pk, before_data, after_data)


@receiver(post_delete, sender=Token)
@receiver(post_delete, sender=Holding)
@receiver(post_delete, sender=Transaction)
@receiver(post_delete, sender=PriceHistory)
def audit_delete(sender, instance, **kwargs):
    before_data = _serialize_instance(instance)
    _write_audit("DELETE", instance._meta.db_table, instance.pk, before_data, None)
