"""Open Lebanon administrative data (English and Arabic) with phone and LBP helpers."""
from __future__ import annotations

import json
from importlib import resources
from typing import Any, Dict, List, Optional, Sequence

from ._normalize import normalize
from .lbp import format_lbp, parse_lbp
from .phone import is_valid_phone, parse_phone

__version__ = "0.2.0"
__all__ = [
    "governorates", "districts", "localities", "get_governorate", "get_district",
    "get_locality", "locality_by_wikidata", "districts_of", "localities_of",
    "search", "normalize", "parse_phone", "is_valid_phone", "format_lbp", "parse_lbp",
]

_DATA: Dict[str, List[Dict[str, Any]]] = json.loads(
    resources.files(__package__).joinpath("data.json").read_text(encoding="utf-8")
)

governorates: List[Dict[str, Any]] = _DATA["governorates"]
districts: List[Dict[str, Any]] = _DATA["districts"]
localities: List[Dict[str, Any]] = _DATA["localities"]

_GOV_BY_ID = {g["id"]: g for g in governorates}
_GOV_BY_ISO = {g["iso"]: g for g in governorates}
_DIST_BY_ID = {d["id"]: d for d in districts}
_LOC_BY_ID = {x["id"]: x for x in localities}
_LOC_BY_WIKIDATA = {x["wikidata"]: x for x in localities if x.get("wikidata")}
_TYPE_LISTS = {"governorate": governorates, "district": districts, "locality": localities}


def get_governorate(id_or_iso: str) -> Optional[Dict[str, Any]]:
    """Find a governorate by id ("beqaa") or ISO 3166-2 code ("LB-BI")."""
    return _GOV_BY_ID.get(id_or_iso) or _GOV_BY_ISO.get(id_or_iso)


def get_district(id: str) -> Optional[Dict[str, Any]]:
    return _DIST_BY_ID.get(id)


def get_locality(id: str) -> Optional[Dict[str, Any]]:
    """Find a locality by its id (e.g. "q3820"). Returns None when not found."""
    if not isinstance(id, str):
        return None
    return _LOC_BY_ID.get(id)


def locality_by_wikidata(wikidata: str) -> Optional[Dict[str, Any]]:
    """Find a locality by Wikidata item id (e.g. "Q3820", lowercase "q" accepted). Returns None when not found."""
    if not isinstance(wikidata, str):
        return None
    qid = wikidata.strip(" \t\n\r")
    key = "Q" + qid[1:] if qid.startswith("q") else qid
    return _LOC_BY_WIKIDATA.get(key)


def districts_of(governorate: str) -> List[Dict[str, Any]]:
    g = get_governorate(governorate)
    return [d for d in districts if g and d["governorate"] == g["id"]]


def localities_of(district_id: str) -> List[Dict[str, Any]]:
    return [x for x in localities if x["district"] == district_id]


def search(query: str, types: Sequence[str] = ("governorate", "district", "locality"), limit: int = 20) -> List[Dict[str, Any]]:
    """Search names in English and Arabic, ignoring case, accents and Arabic spelling variants.

    Returns ``[{"type", "score", "item"}, ...]``, best matches first.
    """
    q = normalize(query)
    if not q:
        return []
    results: List[Dict[str, Any]] = []
    for kind in types:
        for item in _TYPE_LISTS.get(kind, []):
            best = 0
            for name in [item["name_en"], item.get("name_ar"), item.get("name_fr"), *item.get("alt_names", [])]:
                if not name:
                    continue
                n = normalize(name)
                if n == q:
                    best = max(best, 3)
                elif n.startswith(q):
                    best = max(best, 2)
                elif q in n:
                    best = max(best, 1)
            if best:
                results.append({"type": kind, "score": best, "item": item})
    results.sort(key=lambda r: (-r["score"], r["item"]["name_en"]))
    return results[:limit]
