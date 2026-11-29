from __future__ import annotations

from urllib.parse import urlparse

ALLOWED_HTTP_SCHEMES = frozenset({'http', 'https'})
ALLOWED_LINK_SCHEMES = frozenset({'http', 'https', 'mailto'})


def require_non_empty(value: str, field_name: str) -> None:
    if not value or not value.strip():
        raise ValueError(f'{field_name} must not be empty')


def require_http_url(url: str, field_name: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_HTTP_SCHEMES or not parsed.netloc:
        raise ValueError(f'{field_name} must be a valid HTTP(S) URL')


def require_safe_link(url: str, field_name: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_LINK_SCHEMES:
        raise ValueError(f'{field_name} uses an unsupported URL scheme')
    if parsed.scheme in ALLOWED_HTTP_SCHEMES and not parsed.netloc:
        raise ValueError(f'{field_name} must include a host')
    if parsed.scheme == 'mailto' and '@' not in parsed.path:
        raise ValueError(f'{field_name} must contain a valid email address')


def require_email(email: str, field_name: str) -> None:
    require_non_empty(email, field_name)
    if '@' not in email or '.' not in email.split('@')[-1]:
        raise ValueError(f'{field_name} must be a valid email address')
