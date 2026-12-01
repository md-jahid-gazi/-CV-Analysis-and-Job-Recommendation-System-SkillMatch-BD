"""Conservative subject-family normalization. Add approved aliases via workbook."""
from __future__ import annotations
import re
SUBJECT_FAMILIES = {
 "computer_it": ["computer science", "computer science and engineering", "cse", "computer engineering", "computer technology", "information technology", "ict", "software engineering", "information systems", "data science"],
 "electrical_electronics": ["electrical engineering", "electrical and electronic engineering", "eee", "electronics", "electronics engineering", "electrical technology", "electronics technology", "power engineering"],
 "civil": ["civil engineering", "civil technology", "construction technology"],
 "mechanical": ["mechanical engineering", "mechanical technology", "automobile engineering", "power technology", "refrigeration and air conditioning"],
 "architecture": ["architecture", "architectural engineering", "architecture technology"],
 "business": ["business administration", "business studies", "bba", "mba", "management", "marketing", "finance", "accounting", "commerce"],
 "social_science": ["social work", "social welfare", "sociology", "social science", "political science", "public administration", "development studies", "economics"],
 "humanities": ["humanities", "arts", "bangla", "english", "history", "philosophy", "islamic studies", "literature"],
 "law": ["law", "llb", "llm"],
 "medicine_health": ["medicine", "mbbs", "medical science", "public health", "nursing", "midwifery", "dentistry", "bds"],
 "pharmacy": ["pharmacy", "pharmaceutical sciences", "pharmaceutical technology"],
 "agriculture": ["agriculture", "agricultural science", "fisheries", "veterinary", "livestock"],
 "textile": ["textile engineering", "textile technology", "garments design"]
}

def normalize_subjects(text):
    value = re.sub(r"\s+", " ", str(text or "").lower().replace("&", " and "))
    found=set()
    for family, aliases in SUBJECT_FAMILIES.items():
        for alias in aliases:
            if re.search(r"(?<![a-z0-9])"+re.escape(alias)+r"(?![a-z0-9])", value):
                found.add(family); break
    return found

def has_any_discipline_clause(text):
    value = str(text or "").lower()
    patterns = [r"any\s+(?:academic\s+)?discipline", r"any\s+subject", r"any\s+field", r"any\s+stream", r"all\s+disciplines", r"যেকোনো\s*(?:বিষয়|বিভাগ|শাখা)"]
    return any(re.search(p, value, re.I) for p in patterns)
