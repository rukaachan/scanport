import socket
from urllib.parse import urlparse


def normalize_target(target: str) -> str:
    target = target.strip()
    parsed = urlparse(target if "://" in target else f"//{target}", scheme="http")
    host = parsed.hostname or target
    if not host:
        raise ValueError("Enter domain or IP")
    return host


def resolve_target(target: str) -> tuple[str, str]:
    host = normalize_target(target)
    return host, socket.gethostbyname(host)
