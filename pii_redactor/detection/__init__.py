"""
Package exports for entity detection modules.
"""

from pii_redactor.detection.base import BaseDetector
from pii_redactor.detection.regex_detector import RegexDetector
from pii_redactor.detection.presidio_detector import PresidioDetector
from pii_redactor.detection.spacy_detector import SpacyDetector
from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.detection.merger import merge_and_deduplicate

__all__ = [
    "BaseDetector",
    "RegexDetector",
    "PresidioDetector",
    "SpacyDetector",
    "HybridDetector",
    "merge_and_deduplicate",
]
