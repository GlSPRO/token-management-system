import threading


_local = threading.local()


def set_current_username(username: str) -> None:
    _local.username = username


def get_current_username() -> str:
    return getattr(_local, "username", "anonymous")


def clear_current_username() -> None:
    if hasattr(_local, "username"):
        delattr(_local, "username")
