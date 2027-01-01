"""Validation for user-supplied URLs before the app fetches them.

This is a defence-in-depth check against server-side request forgery (SSRF)
when the Streamlit app is hosted somewhere other than a developer laptop:
only http/https URLs with a public-looking host are fetched. It rejects
loopback/private/link-local/reserved IP literals and obvious internal
hostnames. It does not resolve DNS, so it cannot stop DNS-rebinding on its
own; do not expose the custom-URL feature to untrusted users without an
egress proxy or allow-list in front of it.
"""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

_BLOCKED_HOST_SUFFIXES = (".local", ".internal", ".lan", ".home", ".corp")
_BLOCKED_HOSTS = {"localhost"}


def is_safe_public_url(url: str) -> bool:
    """Return True only for http/https URLs pointing at a public host."""
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    if parsed.scheme not in {"http", "https"}:
        return False
    host = parsed.hostname
    if not host:
        return False
    host = host.rstrip(".").lower()
    if host in _BLOCKED_HOSTS or host.endswith(_BLOCKED_HOST_SUFFIXES):
        return False
    # Reject credentials embedded in the URL (https://user:pass@host/...).
    if parsed.username or parsed.password:
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return True  # a DNS name; see module docstring for the caveat
    return ip.is_global
