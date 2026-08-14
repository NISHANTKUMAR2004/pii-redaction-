"""
Entity merger and conflict resolution logic to eliminate duplicate or overlapping PII spans.
"""

from typing import Dict, List
from pii_redactor.models.entity import PIIEntity, PIIType


# Priorities for detector sources when resolving identical spans
DETECTOR_PRIORITY: Dict[str, int] = {
    "regex_detector": 3,
    "presidio_detector": 2,
    "spacy_detector": 1,
}

# High-precision entity types that take priority over context types
HIGH_PRECISION_TYPES = {
    PIIType.SSN,
    PIIType.CREDIT_CARD,
    PIIType.PAN,
    PIIType.AADHAAR,
    PIIType.EMAIL,
    PIIType.IPV4,
    PIIType.IPV6,
    PIIType.IFSC,
}


def merge_and_deduplicate(entities: List[PIIEntity]) -> List[PIIEntity]:
    """
    Deduplicates overlapping PII entity spans based on priority scoring,
    confidence level, span length, and detector source.

    Args:
        entities: Raw list of candidates from all active detectors.

    Returns:
        Clean, sorted, non-overlapping list of PIIEntity objects.
    """
    if not entities:
        return []

    # Custom sorting key:
    # 1. Start character position ascending
    # 2. High precision type boolean descending
    # 3. Span length descending (prefer longer match)
    # 4. Confidence score descending
    # 5. Detector priority descending
    def sort_key(e: PIIEntity):
        is_hp = e.entity_type in HIGH_PRECISION_TYPES
        det_prio = DETECTOR_PRIORITY.get(e.detector_source, 0)
        return (e.start_char, not is_hp, -e.span_length, -e.confidence, -det_prio)

    sorted_candidates = sorted(entities, key=sort_key)
    accepted_entities: List[PIIEntity] = []

    for candidate in sorted_candidates:
        has_overlap = False
        for accepted in accepted_entities:
            if candidate.overlaps_with(accepted):
                has_overlap = True
                break

        if not has_overlap:
            accepted_entities.append(candidate)

    # Final sort by character offset ascending
    return sorted(accepted_entities, key=lambda e: e.start_char)
