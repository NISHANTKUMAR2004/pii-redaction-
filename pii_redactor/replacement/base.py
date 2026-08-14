"""
Abstract base class interface for entity anonymization and replacement generators.
"""

from abc import ABC, abstractmethod
from pii_redactor.models.entity import PIIType


class BaseReplacer(ABC):
    """
    Interface for entity value anonymization and replacement generators.
    """

    @abstractmethod
    def get_replacement(self, entity_type: PIIType, original_text: str) -> str:
        """
        Generates or retrieves a synthetic replacement string for a PII entity.

        Args:
            entity_type: PIIType category.
            original_text: Original raw PII string.

        Returns:
            Realistic synthetic replacement string.
        """
        pass
