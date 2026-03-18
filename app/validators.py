"""Validation helpers for full name, email, and North American phones."""

import re
from typing import Optional

# Allows letters (including accented/French), hyphens, apostrophes, spaces.
# Must start and end with a letter.
_NAME_RE = re.compile(
    r"^[A-Za-zÀ-ÖØ-öø-ÿ]+"
    r"(?:[ '\-][A-Za-zÀ-ÖØ-öø-ÿ]+)+"
    r"$"
)

# RFC-5321-ish email pattern.
# Local part rules:
#   - Allows letters, digits, and: _ % + - ' .
#   - Dots allowed but never consecutive (a..b rejected)
#   - No leading or trailing dot
# Domain part rules:
#   - Each label must start AND end with alphanumeric
#   - Hyphens allowed only in the middle of a label
#   - No consecutive dots (exam..ple rejected)
#   - No leading dot after @
#   - Ends with a 2+ character TLD
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9_%+\-']+"
    r"(?:\.[a-zA-Z0-9_%+\-']+)*"
    r"@"
    r"[a-zA-Z0-9](?:[a-zA-Z0-9\-]*[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9\-]*[a-zA-Z0-9])?)*"
    r"\.[a-zA-Z]{2,}$"
)

# NANP-compliant phone regex.
# Rules enforced:
#   - Optional +1 or 1 country code prefix
#   - Area code: first digit must be 2-9 (NANP rule)
#   - Exchange code: first digit must be 2-9 (NANP rule)
#   - Parentheses must be balanced: either (NXX) or NXX, never mixed
#   - Subscriber number: any 4 digits
# Accepted formats:
#   +1 (416) 555-1234  |  1-416-555-1234
#   (416) 555-1234     |  416-555-1234
#   416.555.1234       |  4165551234
_PHONE_RE = re.compile(
    r"^(?:\+?1[\s.\-]?)?"
    r"(?:\(([2-9][0-9]{2})\)|([2-9][0-9]{2}))"
    r"[\s.\-]?"
    r"([2-9][0-9]{2})"
    r"[\s.\-]?"
    r"([0-9]{4})$"
)

_PHONE_ERROR = (
    "Phone must be a valid North American number "
    "(e.g. +1 (555) 123-4567, 555-123-4567, or 5551234567)."
)

_NAME_ERROR = (
    "Full name must contain at least a first and last name, "
    "use only letters (including accented characters), "
    "hyphens, or apostrophes."
)


def validate_full_name(value: str) -> Optional[str]:
    """Return an error string if the name is invalid, else None.

    Rules:
      - No digits or special characters except hyphens and apostrophes.
      - At least a first and last name (two space-separated tokens minimum).
      - French / accented characters are allowed.
    """
    value = value.strip()
    if not value:
        return "Full name is required."
    if not _NAME_RE.match(value):
        return _NAME_ERROR
    return None


def validate_email(value: str) -> Optional[str]:
    """Return an error string if the email is invalid, else None."""
    value = value.strip()
    if not value:
        return "Email is required."
    if not _EMAIL_RE.match(value):
        return "Email must be a valid address (e.g. user@example.com)."
    return None


def validate_phone(value: str) -> Optional[str]:
    """Return an error string if phone is not a valid NA number, else None."""
    value = value.strip()
    if not value:
        return "Phone number is required."
    if not _PHONE_RE.match(value):
        return _PHONE_ERROR
    return None
