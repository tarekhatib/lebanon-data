"""Lebanese phone numbers (country code +961).

Numbering rules implemented (national significant number, without the trunk "0"):
  mobile    7 digits starting with 3                       e.g. 03 123 456
  mobile    8 digits starting with 70, 71, 76, 78, 79, 81  e.g. 70 123 456
  landline  7 digits starting with 1, 4, 5, 6, 7, 8, 9     e.g. 01 123 456
These follow public numbering-plan information. If the plan changes, update the
constants below and the tests. See CONTRIBUTING.md.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Union

_MOBILE_8 = {"70", "71", "76", "78", "79", "81"}
_LANDLINE_FIRST = set("1456789")


def _invalid(reason: str) -> Dict[str, Any]:
    return {"valid": False, "reason": reason}


def _group(national: str) -> str:
    lead = national[:2] if len(national) == 8 else national[:1]
    rest = national[len(lead):]
    return f"{lead} {rest[:3]} {rest[3:]}"


def parse_phone(value: Union[str, int]) -> Dict[str, Any]:
    """Parse and classify a Lebanese phone number.

    Accepts "+961 3 123 456", "00961 70 123 456", "961-81-123-456", "03 123 456", "70123456".
    Arabic-Indic digits are accepted. Returns a dict; check ``["valid"]``.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return _invalid("not-a-string")
    s = str(value).strip()
    s = re.sub("[٠-٩]", lambda m: str(ord(m.group()) - 0x0660), s)
    s = re.sub("[۰-۹]", lambda m: str(ord(m.group()) - 0x06F0), s)
    if re.search(r"[^\d\s()+.\-]", s):
        return _invalid("invalid-characters")
    had_plus = s.startswith("+")
    s = re.sub(r"\D", "", s)
    if not s:
        return _invalid("empty")

    if s.startswith("00961"):
        s = s[5:]
    elif had_plus or s.startswith("961"):
        if not s.startswith("961"):
            return _invalid("wrong-country-code")
        s = s[3:]
    if s.startswith("0"):
        s = s[1:]  # trunk prefix

    kind = None
    if len(s) == 7 and s[0] == "3":
        kind = "mobile"
    elif len(s) == 8 and s[:2] in _MOBILE_8:
        kind = "mobile"
    elif len(s) == 7 and s[0] in _LANDLINE_FIRST:
        kind = "landline"
    if kind is None:
        return _invalid("unknown-prefix" if len(s) in (7, 8) else "wrong-length")

    grouped = _group(s)
    return {
        "valid": True,
        "type": kind,
        "e164": f"+961{s}",
        "international": f"+961 {grouped}",
        "national": f"0{grouped}",
    }


def is_valid_phone(value: Union[str, int]) -> bool:
    return bool(parse_phone(value)["valid"])
