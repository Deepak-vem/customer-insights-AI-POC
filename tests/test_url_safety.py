"""Tests for the custom-URL SSRF guard."""

import pytest

from utils.url_safety import is_safe_public_url


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/page",
        "http://sub.example.co.uk/path?q=1",
        "https://8.8.8.8/dns",
    ],
)
def test_public_urls_allowed(url):
    assert is_safe_public_url(url) is True


@pytest.mark.parametrize(
    "url",
    [
        "",
        "not a url",
        "ftp://example.com/file",
        "file:///etc/passwd",
        "http://localhost:8501/",
        "http://127.0.0.1/admin",
        "http://10.0.0.5/",
        "http://192.168.1.1/router",
        "http://172.16.0.1/",
        "http://169.254.169.254/latest/meta-data/",
        "http://[::1]/",
        "https://user:pass@example.com/",
        "http://printer.local/",
        "http://service.internal/",
    ],
)
def test_unsafe_urls_blocked(url):
    assert is_safe_public_url(url) is False
