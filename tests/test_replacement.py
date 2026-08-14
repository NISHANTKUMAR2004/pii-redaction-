"""
Unit tests for replacement engine.
"""

from pii_redactor.models.entity import PIIType
from pii_redactor.replacement.consistent_faker import ConsistentFakerReplacer


def test_consistent_faker_mapping():
    replacer = ConsistentFakerReplacer(seed=42)

    # First lookup generates synthetic fake
    fake_name_1 = replacer.get_replacement(PIIType.FULL_NAME, "John Smith")
    
    # Second and third lookups for same original entity return IDENTICAL fake string
    fake_name_2 = replacer.get_replacement(PIIType.FULL_NAME, "John Smith")
    fake_name_3 = replacer.get_replacement(PIIType.FULL_NAME, "John Smith")

    assert fake_name_1 == fake_name_2 == fake_name_3
    assert fake_name_1 != "John Smith"


def test_different_entities_get_different_fakes():
    replacer = ConsistentFakerReplacer(seed=42)
    fake_1 = replacer.get_replacement(PIIType.FULL_NAME, "John Smith")
    fake_2 = replacer.get_replacement(PIIType.FULL_NAME, "Alice Johnson")

    assert fake_1 != fake_2
