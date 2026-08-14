"""
Package exports for entity replacement modules.
"""

from pii_redactor.replacement.base import BaseReplacer
from pii_redactor.replacement.consistent_faker import ConsistentFakerReplacer

__all__ = [
    "BaseReplacer",
    "ConsistentFakerReplacer",
]
