"""Classify education clauses conservatively for imported job circulars."""
from __future__ import annotations
import re
from .qualification_mapper import normalize_qualification
from .subject_mapper import normalize_subjects, has_any_discipline_clause

def parse_job_education(text):
    raw = str(text or "").strip()
    if not raw:
        return {"rule_type":"UNCLEAR", "required_levels":[], "required_subject_families":[], "any_discipline":False, "needs_review":True, "reason":"No education clause found"}
    levels=[]
    # Detect every distinct qualification explicitly named.
    for part in re.split(r"[;,\n]|\bor\b|/", raw, flags=re.I):
        q=normalize_qualification(part)
        if q and q["kind"] not in levels: levels.append(q["kind"])
    subjects=sorted(normalize_subjects(raw))
    any_discipline=has_any_discipline_clause(raw)
    if any_discipline:
        rule="ANY_DISCIPLINE"
    elif subjects:
        rule="EXACT_SUBJECT_OR_LIST"
    elif re.search(r"\b(relevant|related)\s+(?:subject|discipline|field|degree|area)\b", raw, re.I):
        rule="RELEVANT_DEGREE"
    elif re.search(r"\b(or equivalent|equivalent qualification|সমমান)\b", raw, re.I):
        rule="EQUIVALENT"
    elif levels:
        rule="LEVEL_ONLY_SUBJECT_UNCLEAR"
    else:
        rule="UNCLEAR"
    needs_review = rule in {"RELEVANT_DEGREE", "EQUIVALENT", "LEVEL_ONLY_SUBJECT_UNCLEAR", "UNCLEAR"}
    return {"rule_type":rule, "required_levels":levels, "required_subject_families":subjects, "any_discipline":any_discipline, "needs_review":needs_review, "reason":"Parsed automatically; verify against the original circular before treating ambiguous clauses as final" if needs_review else "Clear clause candidate; check original circular"}
