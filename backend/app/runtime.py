"""Explicit browser-origin configuration; an empty value allows no cross-origin clients."""
import os
from urllib.parse import urlsplit

DEFAULT_ORIGINS='http://localhost:5174,http://127.0.0.1:5174'


def frontend_origins(value=None):
    if value is None:
        value=os.getenv('FINORA_FRONTEND_ORIGINS',DEFAULT_ORIGINS)
    result=[]
    for entry in value.split(','):
        origin=entry.strip()
        if not origin:continue
        parsed=urlsplit(origin)
        if (parsed.scheme not in ('http','https') or not parsed.hostname
            or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment
            or '*' in origin or any(ch.isspace() for ch in origin)):
            raise ValueError('FINORA_FRONTEND_ORIGINS must contain explicit HTTP(S) origins')
        try:parsed.port
        except ValueError:raise ValueError('Invalid frontend origin port') from None
        if origin not in result:result.append(origin)
    return result
