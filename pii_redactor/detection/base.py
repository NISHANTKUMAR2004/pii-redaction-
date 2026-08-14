"""
Abstract base class definition for detector plugins.
"""

from abc import ABC, abstractmethod
from typing import List
from pii_redactor.models.entity import PIIEntity


class BaseDetector(ABC):
    """
    Interface for PII detection engine implementations.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier name for this detector algorithm."""
        pass

    @abstractmethod
    def detect(self, text: str) -> List[PIIEntity]:
        """
        Scans input text and identifies candidate PII entities.

        Args:
            text: Raw input text string.

        Returns:
            List of detected PIIEntity objects.
        """
        pass
