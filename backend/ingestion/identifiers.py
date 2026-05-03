from __future__ import annotations

import re


def normalize_identifier(raw: str, fallback: str) -> str:
    value = re.sub(r"[^0-9A-Za-z_]+", "_", raw.strip().lower()).strip("_")
    if not value:
        value = fallback
    if value[0].isdigit():
        value = f"{fallback}_{value}"
    return value


def unique_identifier(base: str, used: set[str]) -> str:
    candidate = base
    index = 2
    while candidate in used:
        candidate = f"{base}_{index}"
        index += 1
    used.add(candidate)
    return candidate
