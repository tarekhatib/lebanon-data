"""Text normalisation used for search. Works for English and Arabic."""
from __future__ import annotations

import re
import unicodedata

_TATWEEL = "ـ"
_ALEF_VARIANTS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_NON_WORD = re.compile(r"[^\w]+", re.UNICODE)


def normalize(value: object) -> str:
    """Lower-case, strip accents and Arabic diacritics, unify Arabic spelling variants."""
    text = unicodedata.normalize("NFKD", str(value if value is not None else ""))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")  # accents, harakat
    text = text.replace(_TATWEEL, "")
    text = text.translate(_ALEF_VARIANTS)
    text = text.replace("ى", "ي")  # alef maqsura -> yaa
    text = text.replace("ة", "ه")  # ta marbuta -> haa
    text = text.lower()
    text = _NON_WORD.sub(" ", text.replace("_", " "))
    return text.strip()
