"""BNQF reference helpers. Framework levels are not automatic job equivalence."""
from .qualification_mapper import BNQF_REFERENCE_LEVEL

def reference_level(qualification_kind):
    return BNQF_REFERENCE_LEVEL.get(qualification_kind)

def meets_minimum_level(candidate_kind, required_kind):
    """Only compare broad hierarchy for same-route/general requirements.

    Do not use this function to infer equivalence for a named subject or a
    circular-specific alternative qualification.
    """
    from .qualification_mapper import LEVEL_ORDER
    return candidate_kind in LEVEL_ORDER and required_kind in LEVEL_ORDER and LEVEL_ORDER[candidate_kind] >= LEVEL_ORDER[required_kind]
