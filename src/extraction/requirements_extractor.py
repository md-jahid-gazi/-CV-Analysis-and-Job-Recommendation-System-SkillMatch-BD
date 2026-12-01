"""Extract required and preferred job requirements from circular text."""
from __future__ import annotations
from typing import Dict
from .job_parser import _section, HEADING_ALIASES
from .skill_taxonomy import extract_skills, extract_certifications, categorize_skills


def extract_requirements(full_text: str) -> Dict[str, object]:
    text = str(full_text or "")
    education = _section(text, HEADING_ALIASES["education"])
    skills = _section(text, HEADING_ALIASES["skills"], 9000)
    other_skills = _section(text, [r"other relevant skills?"], 4000)
    technical = _section(text, [r"technical requirements?"], 4000)
    preferred_skills = _section(text, HEADING_ALIASES["preferred_skills"], 3500)
    responsibilities = _section(text, HEADING_ALIASES["responsibilities"], 6000)
    certifications = _section(text, HEADING_ALIASES["certifications"], 4000)
    preferred_certifications = _section(text, HEADING_ALIASES["preferred_certifications"], 2500) or _section(text, [r"preferred qualifications?", r"desirable qualifications?"], 4000)
    general = _section(text, HEADING_ALIASES["requirements"], 7000)

    required_blob = "\n".join(dict.fromkeys(
        x for x in (skills, other_skills, technical, general, responsibilities) if x
    ))
    required_skills = extract_skills(required_blob)
    preferred_skill_list = extract_skills(preferred_skills)
    required_skills = [x for x in required_skills if x not in preferred_skill_list]
    required_certs = extract_certifications(certifications + "\n" + general)
    preferred_certs = extract_certifications(preferred_certifications)
    required_certs = [x for x in required_certs if x not in preferred_certs]

    return {
        "education_requirement": education,
        "education_status": "specified" if education else "not_specified",
        "required_skills": required_skills,
        "preferred_skills": preferred_skill_list,
        "skill_categories": categorize_skills(required_skills),
        "required_certifications": required_certs,
        "preferred_certifications": preferred_certs,
        "certification_status": "required" if required_certs else ("preferred" if preferred_certs else "not_specified"),
        "skills_text": required_blob,
        "certifications": certifications,
        "requirements_text": general,
        "responsibilities_text": responsibilities,
    }
