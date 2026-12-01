"""Education eligibility gate for CV-to-job matching.

Returns (eligible, status, explanation): True=eligible, False=not eligible,
None=manual review. Uses circular-specific wording; BNQF levels are contextual
references, never blanket equivalence.
"""
from __future__ import annotations
import re
from .qualification_mapper import normalize_qualification, qualification_status, LEVEL_ORDER
from .subject_mapper import normalize_subjects, has_any_discipline_clause
from .job_education_parser import parse_job_education

ANY_DISCIPLINE_PATTERNS = [r"any\s+(?:academic\s+)?discipline", r"any\s+subject", r"any\s+field", r"any\s+stream", r"all\s+disciplines", r"যেকোনো\s*(?:বিষয়|বিভাগ|শাখা)"]

def _extract_candidate_qualifications(cv_text):
    text=str(cv_text or "")
    found=[]
    # Match each alias with local sentence context to avoid a current degree
    # marking every older degree as in-progress.
    from .qualification_mapper import QUALIFICATION_ALIASES
    for kind, aliases in QUALIFICATION_ALIASES.items():
        for alias in aliases:
            for m in re.finditer(r"(?<![a-z0-9])"+re.escape(alias)+r"(?![a-z0-9])", text, re.I):
                left=max(text.rfind("\n",0,m.start()),text.rfind(".",0,m.start()),text.rfind(";",0,m.start()))+1
                ends=[x for x in (text.find("\n",m.end()),text.find(".",m.end()),text.find(";",m.end())) if x>=0]
                right=min(ends) if ends else len(text)
                context=text[left:right]
                item={"kind":kind,"status":qualification_status(context),"context":context}
                if not any(x["kind"]==kind and x["context"]==context for x in found): found.append(item)
    return found

def _required_kinds(requirement):
    from .qualification_mapper import QUALIFICATION_ALIASES
    text=str(requirement or "").lower(); kinds=[]
    for kind, aliases in QUALIFICATION_ALIASES.items():
        if any(re.search(r"(?<![a-z0-9])"+re.escape(a)+r"(?![a-z0-9])",text,re.I) for a in aliases): kinds.append(kind)
    return kinds

def assess_candidate_education(cv_text, job_requirement):
    req=str(job_requirement or "").strip()
    if not req: return None,"not_specified","No structured education requirement was available; manual review is required."
    candidates=_extract_candidate_qualifications(cv_text)
    completed=[q for q in candidates if q["status"]=="COMPLETED"]
    if not candidates: return None,"candidate_education_not_found","Could not reliably identify a qualification in the CV."
    if not completed: return None,"qualification_in_progress","Only an in-progress qualification was identified."
    req_kinds=_required_kinds(req)
    if not req_kinds: return None,"job_education_unparsed","Could not identify the required qualification level from the circular."
    # A clear any-discipline clause accepts any completed recognized degree at
    # the required level. Subject matching is deliberately skipped in this case.
    if has_any_discipline_clause(req):
        for c in completed:
            if any(c["kind"]==r or (r=="bachelors" and c["kind"] in ("masters","doctoral")) or (r=="masters" and c["kind"]=="doctoral") for r in req_kinds):
                return True,"met_any_discipline",f"Completed {c['kind']} qualification meets the stated level; the circular accepts any discipline."
        return False,"degree_level_not_met","The candidate does not have the required completed qualification level."
    req_subjects=normalize_subjects(req)
    # Inspect only the local CV education lines, not the whole CV: technical
    # skills elsewhere must not turn a Social Work degree into a CSE degree.
    education_context=" ".join(q["context"] for q in completed)
    cand_subjects=normalize_subjects(education_context)
    # If the circular names a subject family, require overlap. No generic
    # semantic similarity and no same-level cross-discipline acceptance.
    if req_subjects:
        if not cand_subjects: return None,"discipline_not_found","The required subject is specific, but the candidate's subject could not be verified."
        if req_subjects.isdisjoint(cand_subjects): return False,"discipline_not_related","Candidate subject does not match the subject/discipline specified in the circular."
    elif re.search(r"\b(relevant|related)\s+(?:subject|discipline|field|degree|area)\b",req,re.I):
        return None,"relevant_degree_review","The circular says relevant/related degree but does not define accepted subjects; manual mapping is required."
    elif re.search(r"\b(or equivalent|equivalent qualification|সমমান)\b",req,re.I):
        # Equivalent routes require an approved circular-specific rule.
        exact=[c for c in completed if c["kind"] in req_kinds]
        if not exact: return None,"equivalence_review","An alternative qualification is claimed; verify official/circular-specific equivalence before accepting it."
    for c in completed:
        for r in req_kinds:
            if c["kind"]==r or (r=="bachelors" and c["kind"] in ("masters","doctoral")) or (r=="masters" and c["kind"]=="doctoral"):
                return True,"met",f"Completed {c['kind']} qualification meets the required level and the subject check."
    # A diploma is not a bachelor's degree; BNQF framework level alone cannot
    # upgrade a diploma into a bachelor qualification.
    return False,"degree_level_not_met","No completed qualification matching the required degree level was found."

def assess_education(cv_text, job_requirement):
    return assess_candidate_education(cv_text, job_requirement)
