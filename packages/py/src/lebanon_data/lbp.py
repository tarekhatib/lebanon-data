"""Lebanese pound (LBP) formatting and parsing. Amounts are rounded to whole pounds."""
from __future__ import annotations

import math
import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Union

_SYMBOLS = {"LBP": "LBP", "LL": "LL", "ل.ل.": "ل.ل.", "none": ""}
_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"


def format_lbp(amount: Union[int, float], symbol: str = "LBP", digits: str = "latn", position: str = "after") -> str:
    """Format an amount, e.g. ``format_lbp(1500000) == "1,500,000 LBP"``.

    symbol: "LBP", "LL", "ل.ل." or "none". digits: "latn" or "arab". position: "after" or "before".
    """
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or (isinstance(amount, float) and not math.isfinite(amount)):
        raise TypeError("amount must be a finite number")
    if symbol not in _SYMBOLS:
        raise ValueError(f'unknown symbol "{symbol}"')
    rounded = int(Decimal(str(abs(amount))).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    sep = "٬" if digits == "arab" else ","
    body = f"{rounded:,}".replace(",", sep)
    if digits == "arab":
        body = "".join(_ARABIC_INDIC[int(c)] if c.isdigit() else c for c in body)
    sign = "-" if amount < 0 and rounded != 0 else ""
    sym = _SYMBOLS[symbol]
    if not sym:
        return f"{sign}{body}"
    return f"{sign}{sym} {body}" if position == "before" else f"{sign}{body} {sym}"


def parse_lbp(text: str) -> float:
    """Parse "1,500,000 LBP", "LL 89,500" or "١٬٥٠٠٬٠٠٠ ل.ل." into a number. Returns NaN if it cannot."""
    if not isinstance(text, str):
        return math.nan
    t = re.sub("[٠-٩]", lambda m: str(ord(m.group()) - 0x0660), text)
    t = re.sub("LBP|LL|ل\\.ل\\.|لل", "", t, flags=re.IGNORECASE).strip()
    digits = re.sub(r"\D", "", t)
    if not digits or re.search("[^\\d\\s,.٬\\-]", t):
        return math.nan
    n = int(digits)
    return -n if t.startswith("-") else n
