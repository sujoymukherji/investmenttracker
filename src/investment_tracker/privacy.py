from __future__ import annotations

import hashlib
import hmac
import re


PAN_PATTERN = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")


def normalize_pan(value: str) -> str:
    return re.sub(r"\s+", "", value or "").upper()


def validate_pan(value: str) -> str:
    pan = normalize_pan(value)
    if not PAN_PATTERN.fullmatch(pan):
        raise ValueError("PAN must match Indian PAN format: five letters, four digits, one letter")
    return pan


def pan_fingerprint(pan: str, key: str) -> str:
    normalized = validate_pan(pan)
    digest = hmac.new(key.encode("utf-8"), normalized.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"pan:v1:{digest}"


def pan_last4(pan: str) -> str:
    return validate_pan(pan)[-4:]

