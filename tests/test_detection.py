"""
Unit tests for detection engine modules.
"""

from pii_redactor.detection.merger import merge_and_deduplicate
from pii_redactor.detection.regex_detector import RegexDetector
from pii_redactor.models.entity import PIIEntity, PIIType


def test_regex_detector_ssn_and_email():
    detector = RegexDetector()
    text = "John's SSN is 123-45-6789 and email is john@example.com."
    entities = detector.detect(text)

    types = [e.entity_type for e in entities]
    assert PIIType.SSN in types
    assert PIIType.EMAIL in types

    ssn_entity = next(e for e in entities if e.entity_type == PIIType.SSN)
    assert ssn_entity.text == "123-45-6789"


def test_merger_deduplication():
    e1 = PIIEntity(
        entity_type=PIIType.SSN,
        start_char=0,
        end_char=11,
        text="123-45-6789",
        confidence=0.95,
        detector_source="regex_detector",
    )
    e2 = PIIEntity(
        entity_type=PIIType.PHONE_NUMBER,
        start_char=4,
        end_char=11,
        text="45-6789",
        confidence=0.60,
        detector_source="presidio_detector",
    )

    merged = merge_and_deduplicate([e1, e2])
    assert len(merged) == 1
    assert merged[0].entity_type == PIIType.SSN
    assert merged[0].text == "123-45-6789"
