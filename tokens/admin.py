import os
import tempfile
from io import StringIO

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core import management
from django.db import connection, transaction
from django.http import HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path
from django.utils import timezone

from .models import (
    AnalyticsSnapshot,
    Announcement,
    DividendPayout,
    DividendSchedule,
    Holding,
    Investor,
    Issuer,
    Label,
    PriceHistory,
    Token,
    TokenCreationRequest,
    TokenOrder,
    Transaction,
    UserPreference,
    UserProfile,
)


class AdminRestoreForm(forms.Form):
    backup_file = forms.FileField(label="Backup file (.json)")


@staff_member_required
def audit_log_view(request):
    if not request.user.is_superuser:
        messages.error(request, "Audit log is available only for superuser.")
        return redirect("admin:index")

    username = (request.GET.get("username") or "").strip()
    table_name = (request.GET.get("table_name") or "").strip()
    action = (request.GET.get("action") or "").strip()
    limit_raw = (request.GET.get("limit") or "200").strip()
    try:
        limit = max(10, min(int(limit_raw), 1000))
    except ValueError:
        limit = 200

    rows = []
    error_text = ""
    filters = []
    params = []
    if username:
        filters.append("LOWER(username) LIKE LOWER(%s)")
        params.append(f"%{username}%")
    if table_name:
        filters.append("LOWER(table_name) LIKE LOWER(%s)")
        params.append(f"%{table_name}%")
    if action:
        filters.append("action = %s")
        params.append(action)

    where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""
    sql = f"""
        SELECT id, username, action, table_name, row_id, changed_at, before_data, after_data
        FROM audit_log
        {where_sql}
        ORDER BY changed_at DESC
        LIMIT %s
    """
    params.append(limit)

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            for rec in cursor.fetchall():
                rows.append(
                    {
                        "id": rec[0],
                        "username": rec[1] or "",
                        "action": rec[2] or "",
                        "table_name": rec[3] or "",
                        "row_id": rec[4] or "",
                        "changed_at": rec[5],
                        "before_data": rec[6],
                        "after_data": rec[7],
                    }
                )
    except Exception as exc:
        error_text = str(exc)

    context = {
        **admin.site.each_context(request),
        "title": "Audit log",
        "rows": rows,
        "error_text": error_text,
        "username_filter": username,
        "table_filter": table_name,
        "action_filter": action,
        "limit_filter": limit,
    }
    return TemplateResponse(request, "admin/audit_log.html", context)


@staff_member_required
def backup_restore_view(request):
    if not request.user.is_superuser:
        messages.error(request, "Restore is available only for superuser.")
        return redirect("admin:index")

    form = AdminRestoreForm()
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "backup":
            buffer = StringIO()
            management.call_command(
                "dumpdata",
                "--natural-foreign",
                "--natural-primary",
                "--indent",
                "2",
                stdout=buffer,
            )
            payload = buffer.getvalue()
            filename = f"backup_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
            response = HttpResponse(payload, content_type="application/json; charset=utf-8")
            response["Content-Disposition"] = f'attachment; filename="{filename}"'
            return response

        if action == "restore":
            form = AdminRestoreForm(request.POST, request.FILES)
            if form.is_valid():
                uploaded = form.cleaned_data["backup_file"]
                if not uploaded.name.lower().endswith(".json"):
                    messages.error(request, "Only JSON backups are supported.")
                    return redirect("admin:backup_restore")

                tmp_path = None
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
                        for chunk in uploaded.chunks():
                            tmp.write(chunk)
                        tmp_path = tmp.name

                    with transaction.atomic():
                        management.call_command("flush", interactive=False, verbosity=0)
                        management.call_command("loaddata", tmp_path, verbosity=0)

                    messages.success(request, "Restore completed successfully.")
                    return redirect("admin:backup_restore")
                except Exception as exc:
                    messages.error(request, f"Restore error: {exc}")
                finally:
                    if tmp_path and os.path.exists(tmp_path):
                        os.remove(tmp_path)
            else:
                messages.error(request, "Select a valid backup file.")

    context = {
        **admin.site.each_context(request),
        "title": "Backup and restore",
        "form": form,
    }
    return TemplateResponse(request, "admin/backup_restore.html", context)


original_get_urls = admin.site.get_urls


def get_admin_urls():
    custom_urls = [
        path(
            "maintenance/audit-log/",
            admin.site.admin_view(audit_log_view),
            name="audit_log",
        ),
        path(
            "maintenance/backup-restore/",
            admin.site.admin_view(backup_restore_view),
            name="backup_restore",
        ),
    ]
    return custom_urls + original_get_urls()


admin.site.get_urls = get_admin_urls


@admin.register(Issuer)
class IssuerAdmin(admin.ModelAdmin):
    list_display = ("name", "cash_balance")


@admin.register(Token)
class TokenAdmin(admin.ModelAdmin):
    list_display = ("name", "symbol", "issuer", "total_minted", "max_supply", "price", "is_active", "created_at")
    list_filter = ("is_active", "issuer")


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ("name", "primary_token", "cash_balance", "sales_limit", "popularity_score", "profitability_score")


@admin.register(Investor)
class InvestorAdmin(admin.ModelAdmin):
    list_display = ("name", "cash_balance")


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ("token", "label", "investor", "quantity")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("tx_type", "token", "quantity", "price_per_unit", "created_at")


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ("token", "price", "created_at")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "issuer", "label", "investor")
    raw_id_fields = ("user", "issuer", "label", "investor")


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "theme", "date_format", "time_format", "page_size", "default_currency")
    raw_id_fields = ("user",)


@admin.register(TokenOrder)
class TokenOrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "token",
        "order_type",
        "status",
        "quantity",
        "price_per_unit",
        "reserved_amount",
        "created_at",
    )
    list_filter = ("status", "order_type")
    raw_id_fields = ("token", "issuer", "label", "investor", "created_by")


@admin.register(DividendSchedule)
class DividendScheduleAdmin(admin.ModelAdmin):
    list_display = ("token", "percentage", "scheduled_for", "status", "created_by")
    list_filter = ("status",)
    raw_id_fields = ("token", "created_by")


@admin.register(DividendPayout)
class DividendPayoutAdmin(admin.ModelAdmin):
    list_display = ("schedule", "investor", "payout_amount", "status", "created_at")
    list_filter = ("status",)
    raw_id_fields = ("schedule", "investor")


@admin.register(AnalyticsSnapshot)
class AnalyticsSnapshotAdmin(admin.ModelAdmin):
    list_display = ("token", "as_of", "total_labels", "total_investors", "average_price")
    raw_id_fields = ("token",)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "audience", "created_at")
    raw_id_fields = ("issuer",)


@admin.register(TokenCreationRequest)
class TokenCreationRequestAdmin(admin.ModelAdmin):
    list_display = ("token_name", "symbol", "issuer", "label", "status", "created_at")
    list_filter = ("status",)
    raw_id_fields = ("issuer", "label")
