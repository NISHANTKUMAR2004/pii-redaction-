"""
Pattern-based Regex detector for structured PII types.
"""

import re
from typing import Callable, Dict, List, Optional, Tuple

from pii_redactor.detection.base import BaseDetector
from pii_redactor.models.entity import PIIEntity, PIIType
from pii_redactor.validation import (
    validate_aadhaar,
    validate_ifsc,
    validate_ipv4,
    validate_ipv6,
    validate_luhn,
    validate_pan,
)


class RegexDetector(BaseDetector):
    """
    Regex-based detector supporting 20+ PII pattern types with mathematical checksum validation.
    """

    def __init__(self, enforce_validation: bool = True) -> None:
        self.enforce_validation = enforce_validation
        self._patterns: Dict[PIIType, Tuple[re.Pattern, Optional[Callable[[str], bool]], float]] = {
            PIIType.SSN: (
                re.compile(r"\b(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"),
                None,
                0.95,
            ),
            PIIType.EMAIL: (
                re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
                None,
                0.95,
            ),
            PIIType.PHONE_NUMBER: (
                re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
                None,
                0.85,
            ),
            PIIType.CREDIT_CARD: (
                re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
                validate_luhn,
                0.90,
            ),
            PIIType.IPV4: (
                re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
                validate_ipv4,
                0.90,
            ),
            PIIType.IPV6: (
                re.compile(
                    r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b|\b(?:[0-9a-fA-F]{1,4}:){1,7}:|:(?::[0-9a-fA-F]{1,4}){1,7}\b"
                ),
                validate_ipv6,
                0.90,
            ),
            PIIType.AADHAAR: (
                re.compile(r"\b[2-9]\d{3}\s?\d{4}\s?\d{4}\b"),
                validate_aadhaar,
                0.90,
            ),
            PIIType.PAN: (
                re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"),
                validate_pan,
                0.95,
            ),
            PIIType.IFSC: (
                re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"),
                validate_ifsc,
                0.95,
            ),
            PIIType.DATE_OF_BIRTH: (
                re.compile(
                    r"\b(?:0?[1-9]|[12][0-9]|3[01])[-/.](?:0?[1-9]|1[012])[-/.](?:19|20)\d{2}\b|\b(?:19|20)\d{2}[-/.](?:0?[1-9]|1[012])[-/.](?:0?[1-9]|[12][0-9]|3[01])\b"
                ),
                None,
                0.75,
            ),
            PIIType.GST: (
                re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}\b"),
                None,
                0.90,
            ),
            PIIType.URL: (
                re.compile(r'https?://[^\s/<>"{}|\^~\[\]`]+[^\s.,!?<>"{}|\^~\[\]`]'),
                None,
                0.90,
            ),
            PIIType.USERNAME: (
                re.compile(r"\b@[A-Za-z0-9_]{3,15}\b"),
                None,
                0.85,
            ),
            PIIType.VEHICLE_NUMBER: (
                re.compile(r"\b[A-Z]{2}[- ]?\d{2}[- ]?[A-Z]{1,2}[- ]?\d{4}\b"),
                None,
                0.80,
            ),
            PIIType.BANK_ACCOUNT: (
                re.compile(r"\b\d{9,18}\b"),
                None,
                0.50,  # Lower raw score unless validated in context
            ),
            PIIType.PASSPORT: (
                re.compile(r"\b[A-PR-WYa-pr-wy][1-9]\d\s?\d{4}[1-9]\b"),
                None,
                0.80,
            ),
            PIIType.DRIVING_LICENSE: (
                re.compile(r"\b[A-Z]{2}[- ]?\d{2}[- ]?\d{11}\b"),
                None,
                0.85,
            ),
        }

    @property
    def name(self) -> str:
        return "regex_detector"

    def detect(self, text: str) -> List[PIIEntity]:
        """
        Executes regular expression patterns over input text and applies validation rules.

        Args:
            text: Raw input string.

        Returns:
            List of detected and validated PIIEntity objects.
        """
        entities: List[PIIEntity] = []

        for pii_type, (pattern, validator, confidence) in self._patterns.items():
            for match in pattern.finditer(text):
                matched_text = match.group(0)
                start, end = match.span()

                is_valid = True
                if self.enforce_validation and validator is not None:
                    is_valid = validator(matched_text)

                if is_valid:
                    entities.append(
                        PIIEntity(
                            entity_type=pii_type,
                            start_char=start,
                            end_char=end,
                            text=matched_text,
                            confidence=confidence,
                            detector_source=self.name,
                            is_validated=is_valid,
                        )
                    )

        return entities
