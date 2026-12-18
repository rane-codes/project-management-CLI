"""Input validation helpers (text, email, dates)."""
import re
from datetime import datetime

from dateutil import parser as date_parser  # external package: python-dateutil

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_FORMAT = "%Y-%m-%d"


def clean_text(value, field="Value"):
    """Return `value` stripped of whitespace; raise ValueError if it is empty."""
    if value is None or not str(value).strip():
        raise ValueError(f"{field} cannot be empty.")
    return str(value).strip()


def validate_email(email):
    """Return a cleaned email ('' is allowed); raise ValueError if malformed."""
    email = (email or "").strip()
    if email and not EMAIL_PATTERN.match(email):
        raise ValueError(f"'{email}' is not a valid email address.")
    return email


def validate_date(value):
    """Normalise a date to YYYY-MM-DD, or return None for an empty value.

    ISO dates are parsed strictly. Anything else (e.g. '31 Dec 2026' or
    '31/12/2026') is handed to python-dateutil with day-first ordering.
    """
    if value is None or not str(value).strip():
        return None
    text = str(value).strip()
    try:
        return datetime.strptime(text, DATE_FORMAT).strftime(DATE_FORMAT)
    except ValueError:
        pass
    if not text.isdigit():
        try:
            return date_parser.parse(text, dayfirst=True).strftime(DATE_FORMAT)
        except (ValueError, OverflowError):
            pass
    raise ValueError(f"Invalid date '{text}'. Use YYYY-MM-DD (e.g. 2026-12-31).")
