from django.db import connection
from .audit_context import set_current_username, clear_current_username


class AuditUserContextMiddleware:
    """Attach current username to PostgreSQL session for audit triggers."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        username = getattr(user, "username", None) if getattr(user, "is_authenticated", False) else "anonymous"
        set_current_username(username)
        if connection.vendor == "postgresql":
            with connection.cursor() as cursor:
                cursor.execute("SELECT set_config('app.current_user', %s, false)", [username])
        try:
            return self.get_response(request)
        finally:
            clear_current_username()
