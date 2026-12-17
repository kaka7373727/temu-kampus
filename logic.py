"""Pure business rules (no UI): email validation, matching, report validation."""
import re
from datetime import datetime, timedelta

from config import FMT


def campus_email(email):
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.ac\.id", email.strip().lower()))


def matches(a, b):
    return (a["type"] != b["type"] and a["category"] == b["category"]
            and a["status"] == b["status"] == "active"
            and a["reporter"] != b["reporter"]
            and abs(datetime.strptime(a["time"], FMT) - datetime.strptime(b["time"], FMT)) <= timedelta(days=7))


def validate_report(kind, name, question, answer, safe_point):
    if not name.strip():
        raise ValueError("Item name is required")
    if kind == "found" and not all(v.strip() for v in (question, answer, safe_point)):
        raise ValueError("Found items require a question, an answer, and a safe pickup point")
