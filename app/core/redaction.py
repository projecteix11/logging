import re
from typing import Any

_SENSITIVE_KEYS = frozenset({
    "password", "passwd", "secret", "token", "access_token", "refresh_token",
    "authorization", "cookie", "credit_card", "card_number", "cvv", "pan",
    "ds_signature", "ds_merchantparameters", "ds_signatureversion",
})

_EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)")
_MAX_VALUE_LEN = 2000


def redact_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    """Strip sensitive keys and mask PII from event metadata."""
    cleaned: dict[str, Any] = {}
    for key, value in metadata.items():
        if key.lower() in _SENSITIVE_KEYS:
            cleaned[key] = "***REDACTED***"
            continue

        if isinstance(value, str):
            if len(value) > _MAX_VALUE_LEN:
                value = value[:_MAX_VALUE_LEN] + "…[truncated]"
            value = _EMAIL_RE.sub(r"***@\1", value)

        elif isinstance(value, dict):
            value = redact_metadata(value)

        cleaned[key] = value
    return cleaned
