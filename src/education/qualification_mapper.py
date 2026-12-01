"""Normalize Bangladesh and international qualification names to internal levels.

Internal level numbers are an ordering aid only. They are NOT BNQF equivalence
certificates and do not establish recruitment eligibility by themselves.
"""
from __future__ import annotations
import re

QUALIFICATION_ALIASES = {
    "doctoral": ["phd", "ph.d", "doctorate", "doctoral degree", "dphil", "d.phil"],
    "masters": ["master", "master's", "msc", "m.sc", "ma", "m.a", "mba", "mss", "m.com", "meng", "m.eng", "llm", "mph", "mpa", "med"],
    "postgraduate_diploma": ["postgraduate diploma", "post graduate diploma", "pgd", "postgraduate certificate"],
    "bachelors": ["bachelor", "bachelor's", "bsc", "b.sc", "ba", "b.a", "bba", "bss", "b.com", "beng", "b.eng", "btech", "b.tech", "llb", "honours", "honors", "mbbs", "bds", "bpharm", "b.pharm", "bsn"],
    "diploma": ["diploma in engineering", "diploma engineering", "polytechnic diploma", "diploma"],
    "hsc": ["hsc", "higher secondary", "intermediate", "alim", "a-level", "a level"],
    "ssc": ["ssc", "secondary school certificate", "dakhil", "o-level", "o level"],
    "primary": ["primary", "class five", "class 5", "psc"]
}
LEVEL_ORDER = {"primary": 1, "ssc": 2, "hsc": 3, "diploma": 4, "bachelors": 5, "postgraduate_diploma": 6, "masters": 7, "doctoral": 8}
BNQF_REFERENCE_LEVEL = {"ssc": 3, "hsc": 5, "diploma": 6, "bachelors": 7, "postgraduate_diploma": 8, "masters": 9, "doctoral": 10}

def _norm(text):
    return re.sub(r"\s+", " ", str(text or "").lower().replace("&", " and ")).strip()

def normalize_qualification(text):
    value = _norm(text)
    for kind in ("doctoral", "masters", "postgraduate_diploma", "bachelors", "diploma", "hsc", "ssc", "primary"):
        for alias in sorted(QUALIFICATION_ALIASES[kind], key=len, reverse=True):
            if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", value):
                return {"kind": kind, "internal_level": LEVEL_ORDER[kind], "bnqf_reference_level": BNQF_REFERENCE_LEVEL.get(kind), "matched_alias": alias}
    return None

def qualification_status(text):
    value = _norm(text)
    if re.search(r"\b(enrolled|studying|ongoing|currently pursuing|appearing|running|in progress|চলমান|অধ্যয়নরত)\b", value):
        return "IN_PROGRESS"
    return "COMPLETED"
