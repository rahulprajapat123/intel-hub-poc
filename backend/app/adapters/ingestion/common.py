from __future__ import annotations

import re
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any

from bs4 import BeautifulSoup
from dateutil import parser as date_parser


def extract_text_from_html(html: str, max_chars: int = 4000) -> str:
    soup = BeautifulSoup(html or "", "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.extract()
    text = " ".join(soup.stripped_strings)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_chars]


def parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    try:
        dt = date_parser.parse(value)
        if not dt.tzinfo:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return datetime.now(timezone.utc)


def stable_hash(obj: Any) -> str:
    return sha256(str(obj).encode("utf-8")).hexdigest()


def guess_competitor(text: str) -> str:
    low = (text or "").lower()
    if "amd" in low:
        return "AMD"
    if "nvidia" in low:
        return "Nvidia"
    if "qualcomm" in low:
        return "Qualcomm"
    if "intel" in low:
        return "Intel"
    return "Other"
