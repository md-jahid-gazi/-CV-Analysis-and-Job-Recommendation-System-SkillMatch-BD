"""Bangladesh qualification matching helpers for SkillMatch BD.

Recruitment aid only; it is not a legal/UGC equivalence certificate.
A candidate is eligible only when the qualification level and any mandatory
subject/discipline condition in the circular are positively established.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

ALIASES = {
    "phd": [r"ph\.?d", r"doctorate", r"doctoral"],
    "masters": [r"master(?:'s)?", r"m\.?a\.?", r"m\.?sc\.?", r"mba", r"m\.?com", r"m\.?ss", r"m\.?eng", r"llm", r"mph", r"mpa", r"med"],
    "postgraduate_diploma": [r"post[- ]graduate diploma", r"pgd", r"postgraduate certificate"],
    "bachelors": [r"bachelor(?:'s)?", r"b\.?a\.?", r"b\.?sc\.?", r"bba", r"bss", r"b\.?com", r"b\.?eng", r"b\.?engg", r"b\.?tech", r"llb", r"honours", r"honors", r"mbbs", r"bds", r"bpharm", r"b\.?pharm", r"bsn", r"bsc nursing"],
    "diploma": [r"diploma in engineering", r"diploma in [a-z &/-]+", r"diploma engineering", r"polytechnic diploma", r"diploma"],
    "hsc": [r"hsc", r"higher secondary", r"intermediate", r"a[- ]level", r"alim"],
    "ssc": [r"ssc", r"secondary school certificate", r"dakhil", r"o[- ]level"],
    "vocational": [r"hsc vocational", r"ssc vocational", r"national skills certificate", r"nsc[- ]?[1-6]", r"trade certificate", r"vocational certificate"],
}
BNQF_LEVEL = {"ssc": 3, "vocational": 4, "hsc": 5, "diploma": 6, "bachelors": 7, "postgraduate_diploma": 8, "masters": 9, "phd": 10}

FIELD_ALIASES = {
    "civil": ["civil engineering", "civil technology", "construction technology"],
    "electrical": ["electrical engineering", "electrical technology", "eee", "electrical and electronic", "electronics technology"],
    "mechanical": ["mechanical engineering", "mechanical technology", "power technology", "automobile technology", "refrigeration and air conditioning"],
    "computer_it": ["computer science", "computer science and engineering", "computer applications", "computer engineering", "computer technology", "cse", "software engineering", "information technology", "ict", "data science"],
    "textile": ["textile engineering", "textile technology", "garments design"],
    "architecture": ["architecture", "architectural technology"],
    "business": ["business administration", "business studies", "marketing", "management", "accounting", "finance", "commerce"],
    "humanities": ["humanities", "arts", "bangla", "english", "history", "philosophy", "islamic studies"],
    "social_work": ["social work", "social welfare", "social service"],
    "social_science": ["social science", "sociology", "political science", "economics", "public administration", "anthropology", "development studies"],
    "law": ["law", "llb", "llm"],
    "medicine": ["medicine", "mbbs", "medical"],
    "dental": ["dentistry", "dental", "bds"],
    "pharmacy": ["pharmacy", "pharmaceutical"],
    "nursing": ["nursing", "midwifery"],
    "agriculture": ["agriculture", "agricultural engineering", "fisheries", "veterinary", "livestock"],
}

@dataclass(frozen=True)
class Qualification:
    kind: str
    level: int
    field: str | None = None
    status: str = "completed"


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").lower().replace("&", " and ")).strip()


def _has(text: str, patterns: list[str]) -> bool:
    return any(re.search(r"(?<![a-z0-9])(?:" + p + r")(?![a-z0-9])", text, re.I) for p in patterns)


def fields_in(text: str) -> set[str]:
    t = _norm(text)
    found = set()
    for group, aliases in FIELD_ALIASES.items():
        for alias in aliases:
            if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", t):
                found.add(group)
                break
    # Social Work is a Social Science discipline, but retain its specific identity.
    if "social_work" in found:
        found.add("social_science")
    return found


def _qualification_contexts(text: str):
    """Return local table/line contexts around degree labels, avoiding references/skills."""
    raw = str(text or "")
    lines = [re.sub(r"\s+", " ", x).strip(" |\t") for x in raw.splitlines()]
    lines = [x for x in lines if x]
    patterns = [(kind, re.compile(r"(?<![a-z0-9])(?:" + "|".join(ALIASES[kind]) + r")(?![a-z0-9])", re.I))
                for kind in ("phd", "masters", "postgraduate_diploma", "bachelors", "diploma", "hsc", "ssc", "vocational")]
    contexts = []
    for i, line in enumerate(lines):
        for kind, pattern in patterns:
            if pattern.search(line):
                # CV education tables often split degree, major, institute across adjacent lines.
                context = " ".join(lines[max(0, i-1):min(len(lines), i+3)])
                contexts.append((kind, context, line))
    return contexts


def detect_qualifications(text: str) -> list[Qualification]:
    t = _norm(text)
    out: list[Qualification] = []
    seen = set()
    for kind, context, line in _qualification_contexts(text):
        key = (kind, context)
        if key in seen:
            continue
        seen.add(key)
        # A table row such as "Bachelor (Honors) | Social Work | College" is completed
        # unless the local row explicitly says ongoing/pursuing.
        status = "in_progress" if re.search(r"\b(enrolled|studying|ongoing|currently pursuing|appearing|running|চলমান|অধ্যয়নরত)\b", context, re.I) else "completed"
        found = fields_in(context)
        # Avoid assigning multiple unrelated fields from a wide context; prioritize the
        # closest line, then adjacent table cells. Most CV tables keep major beside degree.
        local_fields = fields_in(line)
        field_set = local_fields or found
        field = sorted(field_set)[0] if field_set else None
        out.append(Qualification(kind, BNQF_LEVEL[kind], field, status))
    return out


def _extract_required(text: str):
    t = _norm(text)
    reqs = [kind for kind in ("phd", "masters", "postgraduate_diploma", "bachelors", "diploma", "hsc", "ssc", "vocational") if _has(t, ALIASES[kind])]
    return reqs


def _any_discipline_allowed(req: str) -> bool:
    patterns = [
        r"\bany\s+(?:academic\s+)?(?:discipline|subject|field|stream)\b",
        r"\ball\s+disciplines\b", r"\bany\s+background\b",
        r"\bany\s+graduate\b", r"\bgraduates?\s+from\s+any\s+discipline\b",
        r"যে\s*কোনো\s*বিষয়", r"সকল\s*বিভাগ",
    ]
    return any(re.search(p, req, re.I) for p in patterns)


def _is_mandatory_subject_clause(req: str) -> bool:
    # A subject named as the degree requirement is mandatory unless explicitly
    # qualified as preferred/advantageous/desirable.
    subject_present = bool(fields_in(req))
    if not subject_present:
        return False
    optional = re.search(r"\b(preferred|preferable|desirable|added advantage|an advantage|will be an advantage)\b", req, re.I)
    mandatory = re.search(r"\b(required|must|only|degree\s+in|(?:bsc|bachelor(?:\s+of\s+science)?|bachelor(?:'s)?)\)?\s+in|major\s+in)\b", req, re.I)
    return bool(mandatory) and not bool(optional)


def assess_education(cv_text: str, job_requirement: str) -> tuple[bool | None, str, str]:
    req = _norm(job_requirement)
    if not req:
        return None, "not_specified", "Circular does not contain a parsed education requirement."
    candidate = [q for q in detect_qualifications(cv_text) if q.status == "completed"]
    if not candidate:
        return None, "candidate_education_not_found", "Candidate's completed qualification could not be identified reliably."
    required = _extract_required(req)
    if not required:
        return None, "job_education_unparsed", "Education wording needs manual review."

    # Candidate must meet the required academic level. Higher academic awards may
    # satisfy lower levels, but a diploma is not treated as a bachelor's degree.
    level_matches = []
    for rk in required:
        target = BNQF_LEVEL[rk]
        for q in candidate:
            if q.level < target:
                continue
            if rk == "bachelors" and q.kind not in ("bachelors", "masters", "phd"):
                continue
            if rk == "masters" and q.kind not in ("masters", "phd"):
                continue
            if rk == "phd" and q.kind != "phd":
                continue
            level_matches.append((rk, q))
    if not level_matches:
        return False, "degree_level_not_met", "No completed qualification at the required academic level was identified."

    # If the circular explicitly says any discipline/subject, accept any subject
    # once the level is met. Do not apply subject filtering in that case.
    if _any_discipline_allowed(req):
        q = level_matches[0][1]
        return True, "met_any_discipline", f"Completed {q.kind.replace('_', ' ')} meets the level; circular accepts any discipline."

    req_fields = fields_in(req)
    if req_fields and _is_mandatory_subject_clause(req):
        candidate_fields = set()
        for q in candidate:
            if q.field:
                candidate_fields.add(q.field)
        # Social Work is also mapped into social_science by fields_in().
        if not candidate_fields:
            return None, "discipline_not_found", "Degree level is met, but the CV's major/discipline could not be confirmed."
        if req_fields.isdisjoint(candidate_fields):
            return False, "discipline_not_related", "Degree level is met, but the candidate's discipline does not meet the subject-specific requirement."
        q = level_matches[0][1]
        return True, "met_level_and_discipline", f"Completed {q.kind.replace('_', ' ')} and related discipline meet the circular requirement."

    q = level_matches[0][1]
    return True, "met_level", f"Completed {q.kind.replace('_', ' ')} meets the stated qualification level."
