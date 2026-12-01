"""Structured extraction for multi-page Bangladesh job circulars."""
from __future__ import annotations
import re
from typing import Dict, List
from .skill_taxonomy import extract_skills, extract_certifications, categorize_skills

HEADINGS = {
    "education": [r"educational requirements?", r"academic qualifications?", r"educational qualifications?", r"education", r"শিক্ষাগত যোগ্যতা"],
    "skills": [r"skills?(?:\s*&\s*expertise)?", r"technical skills?", r"other relevant skills?", r"required skills?", r"key skills?", r"technical requirements?", r"যোগ্যতা ও দক্ষতা", r"দক্ষতা"],
    "preferred_skills": [r"preferred qualifications?", r"preferred skills?", r"additional skills?", r"desirable skills?"],
    "certifications": [r"required certifications?", r"certifications?", r"professional certifications?", r"professional qualification", r"সনদপত্র", r"পেশাগত সনদ"],
    "preferred_certifications": [r"preferred certifications?", r"desirable certifications?", r"certifications? preferred", r"সনদ থাকলে অগ্রাধিকার"],
    "experience": [r"experience(?: requirements?)?", r"work experience", r"professional experience", r"অভিজ্ঞতা"],
    "responsibilities": [r"responsibilities\s*&\s*context", r"key responsibilities", r"job responsibilities", r"responsibilities", r"what you(?:'|’)ll do", r"duties", r"দায়িত্বসমূহ?"],
    "requirements": [r"candidate requirements?", r"job requirements?", r"additional requirements?", r"requirements?", r"qualifications?", r"what you(?:'|’)ll need", r"প্রয়োজনীয় যোগ্যতা"],
    "age": [r"age(?: limit)?", r"বয়স(?:সীমা)?"],
    "salary": [r"salary(?: range)?", r"compensation", r"বেতন"],
    "application": [r"application deadline", r"deadline", r"how to apply"],
}
HEADING_ALIASES = HEADINGS
TITLE_ROLE_WORDS = re.compile(r"(?i)\b(engineer|developer|designer|architect|manager|executive|officer|specialist|analyst|coordinator|technician|consultant|lecturer|teacher|doctor|accountant|operator|supervisor|assistant|intern|representative|sales|marketing)\b")
NON_TITLE = re.compile(r"(?i)^(?:bdjobs|application deadline|deadline|salary|compensation|job location|location|company|education|educational|vacancy|vacancies|published)\b")
GENERIC_TITLES = {"job description", "job context", "requirements", "responsibilities", "career opportunity", "we are hiring", "job circular"}

def _norm(value):
    return re.sub(r"[ \t\u00a0]+", " ", str(value or "")).strip()

def _first(text, patterns):
    for pattern in patterns:
        m = re.search(pattern, text or "", flags=re.I | re.M)
        if m:
            value = _norm(m.group(1)).strip(" :-–—|")
            if value:
                return value
    return ""

def _section(text, aliases, max_chars=8000):
    if not text:
        return ""
    heading = r"(?:" + "|".join(aliases) + r")"
    m = re.search(r"(?im)^[ \t]*" + heading + r"[ \t]*[:：\-–—]?[ \t]*$", text)
    if not m:
        return ""
    tail = text[m.end():]
    all_patterns = [p for group in HEADINGS.values() for p in group]
    all_heading = r"(?:" + "|".join(all_patterns) + r")"
    boundary = re.search(r"(?im)^[ \t]*" + all_heading + r"[ \t]*[:：\-–—]?[ \t]*$", tail)
    if boundary:
        tail = tail[:boundary.start()]
    return tail[:max_chars].strip(" \n\r:-–—")

def _title(text):
    # Explicit labels are strongest, but reject sentence fragments captured after labels.
    explicit = _first(text, [r"(?im)^\s*(?:job title|position title|designation|position|পদের নাম)\s*[:：\-]\s*([^\n]{2,180})"])
    explicit = clean_designation_candidate(explicit)
    if explicit:
        return explicit, "explicit_label"
    lines = [_norm(x).strip(" •|\t-–—") for x in str(text or "").splitlines() if _norm(x)]
    for line in lines[:45]:
        candidate = clean_designation_candidate(line.split(" | ", 1)[0])
        if candidate and not re.search(r"(?i)\b(limited|ltd\.?|company|group|corporation|plc|foundation|university)\b", candidate):
            return candidate, "first_page_role_heading"
    return "", "needs_review"


# Designation validation/recovery helpers. The dataset's source filename commonly
# contains the original Bdjobs title followed by the employer and circular ID.
_ROLE_TERMS = re.compile(
    r"(?i)\b(engineer|developer|designer|architect|manager|executive|officer|specialist|"
    r"analyst|coordinator|technician|consultant|lecturer|teacher|doctor|accountant|"
    r"operator|supervisor|assistant|intern|representative|sales|marketing|trainer|"
    r"technologist|administrator|administrator|auditor|officer|mechanic|electrician|"
    r"nurse|pharmacist|lawyer|advocate|researcher|scientist|editor|producer|"
    r"programmer|planner|inspector|controller|architect|pilot|chef|cook|guard)\b"
)
_BAD_TITLE_PHRASES = re.compile(
    r"(?i)(?:in the subject line|is open for|will involve|would you like|apply now|"
    r"job responsibilities|application deadline|salary\s*:|experience\s*:|"
    r"education(?:al)?\s+(?:requirement|qualification)|candidate should|"
    r"the applicants|recognized university|company is seeking|we are looking|"
    r"along with an updated cv|mentioning the names|bdjobs\.com|http[s]?://)"
)

def clean_designation_candidate(value):
    """Normalize and validate a candidate job title; reject circular body fragments."""
    raw = re.sub(r"\s+", " ", str(value or "")).strip(" \t\r\n•|:;,-–—")
    if re.search(r"(?:[,/&(]|\b(?:and|with|of|for))$", raw, re.I):
        return ""
    if raw.count("(") > raw.count(")") or raw.count("[") > raw.count("]"):
        return ""
    if raw and __import__("unicodedata").category(raw[0]) in {"Mn", "Mc", "Me"}:
        return ""
    if raw.startswith(("ং", "্", "়")):
        return ""
    value = raw
    value = re.sub(r"(?i)\s+Bdjobs\.com.*$", "", value).strip(" .|_-–—")
    if not (5 <= len(value) <= 115):
        return ""
    if _BAD_TITLE_PHRASES.search(value):
        return ""
    if re.search(r"[.!?]$", value):
        return ""
    # Sentence-like fragments and paragraph tails are not designations.
    if len(re.findall(r"\b(?:the|and|or|with|from|for|along|that|which|will|would|should|must|is|are|has|have)\b", value, re.I)) >= 3:
        return ""
    if not _ROLE_TERMS.search(value):
        return ""
    if value.casefold() in {"assistant", "executive", "officer", "manager", "engineer", "sales", "marketing", "technician", "operator"}:
        return ""
    return value

def designation_from_source_file(source_file, company="", known_title=""):
    """Recover original designation from Bdjobs-style source filenames."""
    from pathlib import Path
    stem = Path(str(source_file or "")).stem
    if not stem:
        return ""
    stem = re.sub(r"^\s*\d{1,6}[_ .-]*", "", stem)
    stem = re.sub(r"(?i)\s*Bdjobs(?:\.com)?(?:[_ .-].*)?$", "", stem).strip(" ._-–—")
    # If the extracted title is a truncated prefix of the original filename title,
    # complete it from the filename (e.g. an unclosed parenthesis or trailing '&').
    known = re.sub(r"\s+", " ", str(known_title or "")).strip()
    if known:
        tok = lambda value: re.findall(r"[A-Za-z0-9]+|[\u0980-\u09ff]+|&", value.casefold())
        kt, st = tok(known), tok(stem)
        if kt and len(st) >= len(kt) and st[:len(kt)] == kt:
            # Find the character offset after the known prefix, then extend until
            # parentheses close and any dangling conjunction/operator is completed.
            pos = 0; seen = 0
            for match in re.finditer(r"[A-Za-z0-9]+|[\u0980-\u09ff]+|&", stem, re.I):
                seen += 1
                if seen == len(kt):
                    pos = match.end(); break
            candidate = stem[:pos].strip()
            tail = stem[pos:]
            if candidate.count("(") > candidate.count(")"):
                close = tail.find(")")
                if close >= 0:
                    candidate += tail[:close+1]
            elif candidate.rstrip().endswith("&"):
                next_word = re.match(r"\s*([\w-]+\)?)", tail)
                if next_word:
                    candidate += " " + next_word.group(1)
                    if candidate.count("(") > candidate.count(")"):
                        more = tail[next_word.end():]
                        close = more.find(")")
                        if close >= 0: candidate += more[:close+1]
            completed = clean_designation_candidate(candidate)
            if completed:
                return completed
    employer = re.sub(r"\s+", " ", str(company or "")).strip()
    if employer:
        norm_stem = re.sub(r"[^a-z0-9]+", " ", stem.casefold()).strip()
        norm_employer = re.sub(r"[^a-z0-9]+", " ", employer.casefold()).strip()
        if norm_employer and norm_stem.endswith(norm_employer):
            # Locate the start of the normalized employer suffix in the filename.
            words = re.findall(r"[A-Za-z0-9]+", employer)
            pos = len(stem)
            for word in reversed(words):
                match = re.search(re.escape(word) + r"[\W_]*$", stem[:pos], re.I)
                if not match:
                    break
                pos = match.start()
            if pos >= 3:
                stem = stem[:pos].strip(" ._-–—")
    # When company extraction is corrupt, common legal suffixes still reveal the
    # trailing employer segment in Bdjobs filenames.
    legal = re.search(r"(?i)\b(?:limited|ltd|corporation|corp|group|industries|industry|university|foundation|plc|company|inc|centre|center)\.?$", stem)
    if legal:
        words = stem.split()
        ending = legal.group(0).casefold().rstrip(".")
        if ending in {"centre", "center"}:
            remove_n = 6
        elif re.search(r"(?i)\b(?:industries|industry)\s+ltd\.?$", stem):
            remove_n = 4
        elif re.search(r"(?i)\b(?:limited|ltd)\.?$", stem):
            remove_n = 3
        else:
            remove_n = 3
        if len(words) > remove_n + 1:
            stem = " ".join(words[:-remove_n]).strip(" ._-–—")
    else:
        # Some employers use a distinctive final brand word instead of a legal suffix.
        if re.search(r"(?i)\b(?:chefOnline|tasselo|brac|infinity net bd)$", stem):
            stem = re.sub(r"(?i)\s+(?:chefOnline|tasselo|brac|infinity net bd)$", "", stem).strip()
    return clean_designation_candidate(stem)

def recover_designation(row):
    """Choose a verified title from source filename, structured title, then circular text."""
    get = row.get if hasattr(row, "get") else lambda key, default="": default
    raw_title = get("job_title", get("designation", get("title", "")))
    structured = clean_designation_candidate(raw_title)
    if structured:
        return structured, "structured_title"
    source_title = designation_from_source_file(get("source_file", get("filename", "")), get("company", ""), raw_title)
    if source_title:
        return source_title, "source_filename"
    full = str(get("full_text", get("text", get("description", ""))) or "")
    title, source = _title(full)
    title = clean_designation_candidate(title)
    if title:
        return title, source
    return "", "needs_review"

def _company(text, title):
    explicit = _first(text, [r"^[ \t]*(?:company name|company)[ \t]*[:：][ \t]*([^\n]+)"])
    if explicit:
        return explicit.strip(" .|")
    lines = [_norm(x).strip(" •|\t-–—") for x in str(text or "").splitlines() if _norm(x)]
    for line in lines[:55]:
        if re.search(r"(?i)\b(?:limited|ltd\.?|group|corporation|plc|foundation|university|industries)\b", line) and not TITLE_ROLE_WORDS.search(line) and not re.search(r"(?i)bdjobs|view company|insight", line):
            return line.strip()
    if title:
        title_index = next((i for i, line in enumerate(lines) if title.casefold() in line.casefold()), None)
        if title_index is not None:
            for line in lines[title_index + 1:title_index + 4]:
                if len(line) <= 100 and not TITLE_ROLE_WORDS.search(line) and not re.search(r"(?i)bdjobs|view company|insight|application deadline|vacancy|salary|experience|location", line):
                    return line.strip(" .|")
    return ""

def _label_value(text, labels, max_lookahead=30):
    label = r"(?:" + "|".join(labels) + r")"
    m = re.search(r"(?im)^[ \t]*" + label + r"[ \t]*[:：\-]?[ \t]*(.*?)$", text or "")
    if not m:
        return ""
    value = _norm(m.group(1)).strip(" :-–—|")
    if value:
        return value
    skip = re.compile(r"(?i)^(?:https?://|www\.|bdjobs\.com|salary\s*:|experience\s*:|vacancy\s*:|published\s*:|application deadline|applicants|requirements|education|at least|additional requirements|responsibilities|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}:\d{2})")
    for line in (text or "")[m.end():].splitlines()[:max_lookahead]:
        line = _norm(line).strip(" •|\t-–—")
        if line and not skip.search(line):
            return line[:300]
    return ""

def _location_value(text):
    terms = re.compile(r"(?i)\b(?:bangladesh|dhaka|chattogram|chittagong|sylhet|khulna|rajshahi|barishal|rangpur|mymensingh|cox.?s? bazar|anywhere|remote|hybrid|work from home)\b")
    for line in (text or "").splitlines():
        candidate = _norm(line).strip(" •|\t-–—")
        candidate = re.sub(r"(?i)^.*?\bLocation\s*[:：]\s*", "", candidate)
        if terms.search(candidate) and len(candidate) <= 100 and not re.search(r"(?i)bdjobs|http|address|published|deadline", candidate):
            return candidate
    return ""

def _experience_years(text):
    m = re.search(r"(?i)(?:at least|minimum|min\.?|over|more than)?\s*(\d{1,2})\s*(?:\+\s*)?(?:years?|yrs?)", str(text or ""))
    return int(m.group(1)) if m else None

def _experience_bounds(text):
    m = re.search(r"(?i)(\d{1,2})\s*(?:-|to)\s*(\d{1,2})\s*(?:years?|yrs?)", str(text or ""))
    return (int(m.group(1)), int(m.group(2))) if m else (_experience_years(text), None)

def _education_details(text):
    value = str(text or "")
    patterns = [
        ("phd", r"\b(?:ph\.?d|doctorate|doctoral)\b"),
        ("masters", r"\b(?:master'?s?|msc|m\.?sc|mba|meng|m\.?eng)\b"),
        ("bachelors", r"\b(?:bachelor'?s?|bsc|b\.?sc|beng|b\.?eng|b\.?tech|btech|bba|honou?rs?)\b"),
        ("diploma", r"\b(?:diploma|polytechnic)\b"),
        ("hsc", r"\b(?:hsc|higher secondary|intermediate)\b"),
        ("ssc", r"\b(?:ssc|secondary|o[- ]level)\b"),
    ]
    level = next((name for name, pattern in patterns if re.search(pattern, value, re.I)), "")
    field = ""
    m = re.search(r"(?i)(?:degree\s+in|bachelor'?s?\s+(?:degree\s+)?in|master'?s?\s+(?:degree\s+)?in|in)\s+([A-Za-z][A-Za-z &/,().-]{2,100})", value)
    if m:
        field = re.split(r"(?i)\b(?:or|and|with|from|having|equivalent|related)\b|[.;\n]", m.group(1))[0].strip(" ,.-")
    return {"education_level": level, "education_subject": field, "education_requirement": _norm(value)}

def _salary_bounds(text):
    nums = re.findall(r"(?<![A-Za-z])\d[\d,]*(?:\.\d+)?", str(text or ""))
    values = [float(x.replace(",", "")) for x in nums[:2]]
    if not values:
        return None, None
    return (values[0], values[0]) if len(values) == 1 else (min(values), max(values))

def _company_address(text):
    m = re.search(r"(?is)\bAddress\s*:\s*(.{8,300}?)(?:\n\s*\n|Would you like|View Company|Report this Job|$)", text or "")
    if not m:
        return ""
    value = re.split(r"(?i)Would you like to know more|View Company|Report this Job", m.group(1))[0]
    return _norm(re.sub(r"\s+", " ", value))

def parse_job_text(text: str) -> Dict[str, object]:
    full = str(text or "")
    title, title_source = _title(full)
    company = _company(full, title)

    # Prefer explicitly labelled metadata values; Bdjobs sometimes puts several on one line.
    salary = _first(full, [r"\bSalary\s*[:：]\s*(.*?)(?=\s+Experience\s*[:：]|\s+Location\s*[:：]|$)"])
    if not salary:
        salary = _label_value(full, [r"salary", r"compensation", r"বেতন"])
    if re.search(r"(?i)negotiable|আলোচনা\s*সাপেক্ষে", salary):
        salary = "Negotiable"

    location = _location_value(full)
    if not location:
        location = _first(full, [r"^\s*(?:job location|location)\s*[:：]\s*([^\n]+)"])

    exp = _first(full, [r"^[ \t]*Experience[ \t]*[:：][ \t]*([^\n]+)"])
    if not exp:
        exp = _section(full, HEADINGS["experience"], 1800)
    if not exp:
        exp = _label_value(full, [r"experience", r"work experience", r"professional experience", r"অভিজ্ঞতা"])

    edu = _section(full, HEADINGS["education"], 3500)
    if not edu:
        edu = _label_value(full, [r"education", r"educational requirements?", r"academic qualifications?", r"শিক্ষাগত যোগ্যতা"])

    skills_section = _section(full, HEADINGS["skills"], 9000)
    preferred_skills_section = _section(full, HEADINGS["preferred_skills"], 4000)
    responsibilities = _section(full, HEADINGS["responsibilities"], 9000)
    additional_requirements = _section(full, [r"additional requirements?"], 9000)
    key_responsibilities = _section(full, [r"key responsibilities"], 9000)
    general_requirements = _section(full, HEADINGS["requirements"], 9000)
    skill_evidence = "\n".join(x for x in [skills_section, preferred_skills_section, responsibilities, additional_requirements, key_responsibilities, general_requirements] if x)
    req_skills = extract_skills(skill_evidence)
    preferred_skills = extract_skills(preferred_skills_section)
    req_skills = sorted(set(req_skills) - set(preferred_skills), key=str.casefold)

    required_cert_section = _section(full, HEADINGS["certifications"], 4000)
    preferred_cert_section = _section(full, HEADINGS["preferred_certifications"], 3000) or _section(full, [r"preferred qualifications?", r"desirable qualifications?"], 4000)
    req_certs = extract_certifications(required_cert_section + "\n" + additional_requirements + "\n" + general_requirements)
    preferred_certs = extract_certifications(preferred_cert_section)
    req_certs = sorted(set(req_certs) - set(preferred_certs), key=str.casefold)

    deadline = _first(full, [r"(?:application deadline|deadline)\s*[:：]?\s*([0-9]{1,2}\s+[A-Za-z]{3,9}\s+20\d{2}|[0-9]{1,2}[/-][0-9]{1,2}[/-]20\d{2}|20\d{2}-[0-9]{2}-[0-9]{2})"])
    employment = _label_value(full, [r"employment status", r"employment type", r"চাকরির ধরন"])
    age = _label_value(full, [r"age(?: limit)?", r"বয়স(?:সীমা)?"])
    vacancy_match = re.search(r"(?i)\bVacancy\s*[:：]\s*(\d+)", full)
    vacancy_count = int(vacancy_match.group(1)) if vacancy_match else None
    published = _first(full, [r"\bPublished\s*[:：]\s*([^\n]+)"])
    industry_match = re.search(r"(?i)\b(Information Technology\s*\(IT\)|Banking|Telecommunication|Manufacturing|Education|Healthcare|Pharmaceuticals?|NGO|Development)\b", full)
    industry = _norm(industry_match.group(1)) if industry_match else ""
    size_match = re.search(r"(?i)(\d+\s*[-–]\s*\d+\s+Employees|\d+\+?\s+Employees)", full)
    company_size = _norm(size_match.group(1)) if size_match else ""
    salary_min, salary_max = _salary_bounds(salary)
    exp_min, exp_max = _experience_bounds(exp)

    return {
        "job_title": title, "job_title_source": title_source, "needs_review": title_source == "needs_review",
        "company": company, "company_address": _company_address(full), "industry": industry,
        "company_size": company_size, "location": location, "salary_text": salary,
        "salary_min": salary_min, "salary_max": salary_max, "vacancy_count": vacancy_count,
        "experience": exp, "experience_min_years": exp_min, "experience_max_years": exp_max,
        "age_requirement": age, "education": edu, **_education_details(edu),
        "education_status": "specified" if edu else "not_specified",
        "skills_text": skill_evidence, "required_skills": req_skills, "preferred_skills": preferred_skills,
        "skill_categories": categorize_skills(req_skills), "certifications": required_cert_section,
        "required_certifications": req_certs, "preferred_certifications": preferred_certs,
        "certification_status": "required" if req_certs else ("preferred" if preferred_certs else "not_specified"),
        "requirements_text": general_requirements, "responsibilities_text": responsibilities,
        "employment_type": employment, "application_deadline": deadline, "published_date": published,
        "full_text": full,
    }
