"""Education eligibility and reference-data management for SkillMatch BD."""
from .education_matcher import assess_education, assess_candidate_education, normalize_qualification
__all__ = ["assess_education", "assess_candidate_education", "normalize_qualification"]
